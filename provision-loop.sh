#!/bin/bash
# Waits until Paperless migrations are done, copies the demo samples into the
# consume folder once, then runs provision.py repeatedly for ~15 minutes so the
# samples get their type, correspondent, owner, group permissions and tags.
DATA="${PAPERLESS_DATA_DIR:-/usr/src/paperless/data}"
STATE="$DATA/.deepware-provision"
CONSUME="${PAPERLESS_CONSUMPTION_DIR:-/usr/src/paperless/consume}"
cd /usr/src/paperless/src || exit 1


echo "[provision-loop] waiting for database migrations"
for i in $(seq 1 180); do
  if python3 manage.py migrate --check >/dev/null 2>&1; then break; fi
  sleep 5
done
mkdir -p "$STATE"
echo "[provision-loop] migrations done"

run_provision() {
  python3 manage.py shell < /usr/local/bin/provision.py 2>&1 | grep -E '^\[provision\]|Error|Traceback|error' || true
}

# Create structure and users first, then import the samples once.
run_provision

if [ ! -f "$STATE/samples-copied" ]; then
  mkdir -p "$CONSUME"
  for f in /opt/deepware-samples/*.pdf; do
    base="$(basename "$f")"
    cp "$f" "$CONSUME/.tmp-$base" && mv "$CONSUME/.tmp-$base" "$CONSUME/$base"
  done
  chown -R paperless:paperless "$CONSUME" 2>/dev/null || true
  touch "$STATE/samples-copied"
  echo "[provision-loop] demo samples copied into consume folder"
else
  echo "[provision-loop] demo samples already imported earlier; not copying again"
fi

for i in $(seq 1 90); do
  sleep 10
  run_provision
done
echo "[provision-loop] finished"
