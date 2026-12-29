#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin" "$tmp/backups"

cat > "$tmp/bin/pg_dump" <<'SH'
#!/usr/bin/env bash
set -Eeuo pipefail
[[ -f "$PGPASSFILE" ]]
[[ "$(stat -c '%a' "$PGPASSFILE")" == "600" ]]
grep -Fq 'host.example:5432:neondb:user:p@ss\:word' "$PGPASSFILE"
[[ "$*" != *'p@ss:word'* ]]
out=""
while (($#)); do
  if [[ "$1" == "--file" ]]; then out="$2"; shift 2; else shift; fi
done
printf 'fake-postgres-dump' > "$out"
SH
cat > "$tmp/bin/pg_restore" <<'SH'
#!/usr/bin/env bash
set -Eeuo pipefail
[[ -f "$PGPASSFILE" ]]
[[ "$(stat -c '%a' "$PGPASSFILE")" == "600" ]]
grep -Fq 'host.example:5432:neondb:user:p@ss\:word' "$PGPASSFILE"
[[ "$*" != *'p@ss:word'* ]]
restored=""
for arg in "$@"; do restored="$arg"; done
[[ "$(cat "$restored")" == "fake-postgres-dump" ]]
: > "$PGRESTORE_MARKER"
SH
chmod +x "$tmp/bin/"*
command -v openssl >/dev/null 2>&1
command -v python3 >/dev/null 2>&1
export PATH="$tmp/bin:$PATH"
export DATABASE_URL='postgresql+psycopg://user:p%40ss%3Aword@host.example:5432/neondb?sslmode=require'
export BACKUP_DIR="$tmp/backups"
export BACKUP_PASSPHRASE='test-only-backup-passphrase'
export PGRESTORE_MARKER="$tmp/pg_restore_called"

# New backups must use the versioned AES-GCM envelope and hide plaintext.
bash "$ROOT/scripts/backup-neon.sh" </dev/null
backup="$(find "$BACKUP_DIR" -name '*.dump.enc' -print -quit)"
[[ -n "$backup" && -s "$backup" && -s "$backup.sha256" ]]
python3 - "$backup" <<'PY'
import sys
from pathlib import Path
data = Path(sys.argv[1]).read_bytes()
assert data.startswith(b"EAMAILBK"), "new backup does not have the AES-GCM format marker"
assert b"fake-postgres-dump" not in data, "plaintext found in encrypted backup"
PY

# Correct passphrase must authenticate and restore the original bytes.
printf 'RESTORE\n' | bash "$ROOT/scripts/restore-neon.sh" "$backup"
[[ -f "$PGRESTORE_MARKER" ]]

# Wrong passphrase must fail authentication before pg_restore is invoked.
rm -f "$PGRESTORE_MARKER"
if printf 'RESTORE\n' | BACKUP_PASSPHRASE='wrong-passphrase' bash "$ROOT/scripts/restore-neon.sh" "$backup" >/dev/null 2>&1; then
  echo "ERROR: AES-GCM restore unexpectedly accepted a wrong passphrase." >&2
  exit 1
fi
[[ ! -e "$PGRESTORE_MARKER" ]]

# Modified ciphertext must fail GCM authentication even with a fresh checksum sidecar.
cp "$backup" "$tmp/tampered.dump.enc"
cp "$backup.sha256" "$tmp/tampered.dump.enc.sha256"
printf 'x' >> "$tmp/tampered.dump.enc"
(cd "$tmp" && sha256sum tampered.dump.enc > tampered.dump.enc.sha256)
if printf 'RESTORE\n' | bash "$ROOT/scripts/restore-neon.sh" "$tmp/tampered.dump.enc" >/dev/null 2>&1; then
  echo "ERROR: AES-GCM restore unexpectedly accepted tampered ciphertext." >&2
  exit 1
fi
[[ ! -e "$PGRESTORE_MARKER" ]]

# A legacy OpenSSL AES-CBC backup must remain restorable.
printf 'fake-postgres-dump' > "$tmp/legacy.dump"
printf '%s' "$BACKUP_PASSPHRASE" | openssl enc -aes-256-cbc -pbkdf2 -iter 600000 -salt -pass stdin -in "$tmp/legacy.dump" -out "$tmp/legacy.dump.enc"
(cd "$tmp" && sha256sum legacy.dump.enc > legacy.dump.enc.sha256)
printf 'RESTORE\n' | bash "$ROOT/scripts/restore-neon.sh" "$tmp/legacy.dump.enc"
[[ -f "$PGRESTORE_MARKER" ]]

# The legacy sidecar still detects accidental ciphertext changes before decryption.
cp "$tmp/legacy.dump.enc" "$tmp/legacy-tampered.dump.enc"
printf '%s  legacy-tampered.dump.enc\\n' "$(sha256sum "$tmp/legacy.dump.enc" | cut -d' ' -f1)" > "$tmp/legacy-tampered.dump.enc.sha256"
printf 'x' >> "$tmp/legacy-tampered.dump.enc"
if printf 'RESTORE\\n' | bash "$ROOT/scripts/restore-neon.sh" "$tmp/legacy-tampered.dump.enc" >/dev/null 2>&1; then
  echo "ERROR: legacy restore unexpectedly accepted a checksum-mismatched backup." >&2
  exit 1
fi

echo "AES-GCM backup and backward-compatible legacy restore tests passed."
