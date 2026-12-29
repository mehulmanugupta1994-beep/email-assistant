# Encrypted database backups and recovery

## New backup format

New backups created by `scripts/backup-neon.sh` use authenticated AES-256-GCM through the Python `cryptography` package (already pinned in `backend/requirements.txt`). Run the helper with a Python environment that has the project dependencies installed, for example `python3 -m pip install -r backend/requirements.txt`, or install the pinned `cryptography==44.0.2` package in the interpreter used by the scripts. The versioned binary envelope contains a format marker, version, PBKDF2 iteration count, a fresh 16-byte random salt, a fresh 12-byte GCM nonce, and the authenticated ciphertext/tag. The complete header is authenticated as additional data.

The encryption key is derived from the backup passphrase with PBKDF2-HMAC-SHA-256 (600,000 iterations). A wrong passphrase or any change to the header/ciphertext fails authentication before plaintext is written for restore. The helper accepts only bounded KDF iteration counts to prevent untrusted backup headers from requesting unbounded work.

The existing `.sha256` sidecar is retained for transport/storage corruption checks. It is not used as a substitute for GCM authentication.

## Passphrase handling

- Set `BACKUP_PASSPHRASE` in a protected shell environment to run non-interactively, or omit it to enter and confirm a passphrase at the terminal.
- Never put a real passphrase in shell history, source control, an issue, a log, or chat.
- Keep the passphrase separately from the encrypted backup. Losing it makes the backup unrecoverable.
- Backup output files and temporary plaintext files are created with restrictive permissions; temporary plaintext is removed when the script exits.

## Backward-compatible restore

`scripts/restore-neon.sh` detects the new authenticated format automatically. It also retains support for the previous OpenSSL `enc -aes-256-cbc -pbkdf2 -iter 600000 -salt` format, including its OpenSSL `Salted__` envelope and PBKDF2-HMAC-SHA-256 key derivation.

Legacy AES-CBC backups are unauthenticated. Their existing SHA-256 sidecar can detect accidental corruption if it is present, but an unkeyed checksum cannot prove authenticity or prevent deliberate replacement. A wrong legacy passphrase will normally fail padding validation, but CBC has no authentication tag, so it cannot provide the deterministic wrong-passphrase/tampering rejection guaranteed by AES-GCM. The restore helper prints a warning when it decrypts a legacy backup. Do not treat a legacy restore as having GCM's tamper protection. After a successful legacy recovery, create a fresh AES-GCM backup.

## Restore safety

- Restore only into a newly created, empty target database. The restore script does not drop existing objects.
- The script requires typing `RESTORE` before writing to the target.
- Verify the restored application, mailbox counts and critical records before switching production traffic.
- CI tests cover new AES-GCM encryption, correct and incorrect passphrases, ciphertext tampering, and a legacy OpenSSL AES-CBC restore fixture. CI does not perform a production Neon restore.
