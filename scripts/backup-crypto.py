#!/usr/bin/env python3
"""Versioned authenticated backup encryption with legacy OpenSSL CBC restore."""
from __future__ import annotations

import getpass
import hashlib
import os
import struct
import sys
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import padding

MAGIC = b"EAMAILBK"
VERSION = 1
ITERATIONS = 600_000
MIN_ITERATIONS = 100_000
MAX_ITERATIONS = 2_000_000
SALT_BYTES = 16
NONCE_BYTES = 12
HEADER = struct.Struct(">8sBI16s12s")
LEGACY_PREFIX = b"Salted__"
LEGACY_ITERATIONS = 600_000


def passphrase(confirm: bool = False) -> bytes:
    value = os.environ.get("BACKUP_PASSPHRASE")
    if value is None:
        value = getpass.getpass("Backup passphrase: ")
        if confirm:
            again = getpass.getpass("Confirm backup passphrase: ")
            if value != again:
                raise SystemExit("ERROR: Passphrases did not match.")
    if not value:
        raise SystemExit("ERROR: Backup passphrase cannot be empty.")
    return value.encode("utf-8")


def encrypt(source: Path, destination: Path) -> None:
    secret = passphrase(confirm=True)
    salt = os.urandom(SALT_BYTES)
    nonce = os.urandom(NONCE_BYTES)
    header = HEADER.pack(MAGIC, VERSION, ITERATIONS, salt, nonce)
    key = hashlib.pbkdf2_hmac("sha256", secret, salt, ITERATIONS, dklen=32)
    ciphertext = AESGCM(key).encrypt(nonce, source.read_bytes(), header)
    destination.write_bytes(header + ciphertext)
    os.chmod(destination, 0o600)
    print("Created authenticated AES-256-GCM backup.")


def decrypt_gcm(data: bytes, destination: Path, secret: bytes) -> None:
    if len(data) < HEADER.size + 16:
        raise SystemExit("ERROR: Encrypted backup is truncated.")
    magic, version, iterations, salt, nonce = HEADER.unpack(data[:HEADER.size])
    if magic != MAGIC or version != VERSION:
        raise SystemExit("ERROR: Unsupported authenticated backup format.")
    if not MIN_ITERATIONS <= iterations <= MAX_ITERATIONS:
        raise SystemExit("ERROR: Backup KDF parameters are outside safe limits.")
    key = hashlib.pbkdf2_hmac("sha256", secret, salt, iterations, dklen=32)
    try:
        plaintext = AESGCM(key).decrypt(nonce, data[HEADER.size:], data[:HEADER.size])
    except Exception as exc:
        raise SystemExit("ERROR: Authentication failed: wrong passphrase or modified backup.") from exc
    destination.write_bytes(plaintext)
    os.chmod(destination, 0o600)
    print("Authenticated AES-256-GCM backup verified and decrypted.")


def decrypt_legacy_cbc(data: bytes, destination: Path, secret: bytes) -> None:
    # Legacy files were produced by: openssl enc -aes-256-cbc -pbkdf2
    # -iter 600000 -salt. OpenSSL's default PBKDF2 digest is SHA-256.
    if len(data) < 16 or not data.startswith(LEGACY_PREFIX):
        raise SystemExit("ERROR: Unknown or unsupported backup format.")
    salt = data[8:16]
    material = hashlib.pbkdf2_hmac("sha256", secret, salt, LEGACY_ITERATIONS, dklen=48)
    try:
        decryptor = Cipher(algorithms.AES(material[:32]), modes.CBC(material[32:])).decryptor()
        padded = decryptor.update(data[16:]) + decryptor.finalize()
        unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
        plaintext = unpadder.update(padded) + unpadder.finalize()
    except ValueError as exc:
        raise SystemExit("ERROR: Legacy backup decryption failed; check its passphrase or file integrity.") from exc
    destination.write_bytes(plaintext)
    os.chmod(destination, 0o600)
    print("WARNING: Restored legacy AES-CBC backup. This legacy format is not authenticated;")
    print("rely on its existing SHA-256 sidecar for accidental-corruption detection only.")


def main() -> int:
    if len(sys.argv) != 4 or sys.argv[1] not in {"encrypt", "decrypt"}:
        print("Usage: backup-crypto.py encrypt|decrypt INPUT OUTPUT", file=sys.stderr)
        return 2
    action, source_name, destination_name = sys.argv[1:]
    source, destination = Path(source_name), Path(destination_name)
    if action == "encrypt":
        encrypt(source, destination)
        return 0
    secret = passphrase()
    data = source.read_bytes()
    if data.startswith(MAGIC):
        decrypt_gcm(data, destination, secret)
    else:
        decrypt_legacy_cbc(data, destination, secret)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
