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
grep -Fq 'host.example:5432:neondb:user:p@ss\\:word' "$PGPASSFILE"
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
grep -Fq 'host.example:5432:neondb:user:p@ss\\:word' "$PGPASSFILE"
[[ "$*" != *'p@ss:word'* ]]
restored=""
for arg in "$@"; do restored="$arg"; done
[[ "$(cat "$restored")" == "fake-postgres-dump" ]]
SH
chmod +x "$tmp/bin/"*
# Use the real OpenSSL binary: the previous shim only copied bytes and did not
# exercise encryption, decryption, passphrase handling, or ciphertext integrity.
command -v openssl >/dev/null 2>&1
export PATH="$tmp/bin:$PATH"
export DATABASE_URL='postgresql+psycopg://user:p%40ss%3Aword@host.example:5432/neondb?sslmode=require'
export BACKUP_DIR="$tmp/backups"
export BACKUP_PASSPHRASE='test-only-backup-passphrase'

bash "$ROOT/scripts/backup-neon.sh" </dev/null
backup="$(find "$BACKUP_DIR" -name '*.dump.enc' -print -quit)"
[[ -n "$backup" && -s "$backup" && -s "$backup.sha256" ]]
if grep -aFq 'fake-postgres-dump' "$backup"; then
  echo "ERROR: plaintext dump content found in encrypted backup." >&2
  exit 1
fi

# A correct passphrase must decrypt the backup and deliver the original dump
# bytes to pg_restore.
printf 'RESTORE\\n%s\\n' "$BACKUP_PASSPHRASE" | bash "$ROOT/scripts/restore-neon.sh" "$backup"

# A wrong passphrase must fail closed before pg_restore is invoked.
if printf 'RESTORE\\nwrong-passphrase\\n' | bash "$ROOT/scripts/restore-neon.sh" "$backup" >/dev/null 2>&1; then
  echo "ERROR: restore unexpectedly accepted a wrong passphrase." >&2
  exit 1
fi

# Checksum verification must reject a modified encrypted backup.
cp "$backup" "$tmp/tampered.dump.enc"
cp "$backup.sha256" "$tmp/tampered.dump.enc.sha256"
printf 'x' >> "$tmp/tampered.dump.enc"
if printf 'RESTORE\\n%s\\n' "$BACKUP_PASSPHRASE" | bash "$ROOT/scripts/restore-neon.sh" "$tmp/tampered.dump.enc" >/dev/null 2>&1; then
  echo "ERROR: restore unexpectedly accepted a checksum-mismatched backup." >&2
  exit 1
fi

echo "Backup/restore cryptographic harness passed."
