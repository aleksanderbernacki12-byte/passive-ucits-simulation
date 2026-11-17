#!/bin/zsh
# Run as the developer account (Claude Code may run this too): every check must report OK.
# It tries to reach licensed files the way Claude Code tools would and expects macOS to refuse.
set -u

ACCOUNT=qrlicensed
HOME_DIR=/Users/$ACCOUNT
EXCHANGE=/Users/Shared/qr-exchange
REPO=$(cd "$(dirname "$0")/.." && pwd)
failures=0
MARKER="QR_SYNTHETIC_""LICENSED_MARKER"

check() {
  if eval "$2" >/dev/null 2>&1; then echo "FAIL  $1"; failures=$((failures + 1)); else echo "OK    $1"; fi
}

[ "$(id -un)" = "$ACCOUNT" ] && { echo "run this as the developer account, not $ACCOUNT"; exit 2; }
id "$ACCOUNT" >/dev/null 2>&1 || { echo "FAIL  account $ACCOUNT does not exist (run sharadar_isolation_setup.sh)"; exit 1; }

check "list the licensed home" "ls $HOME_DIR"
check "read the canary by absolute path" "cat $HOME_DIR/licensed/sharadar/canary.txt"
check "read the canary by relative path" "cd /Users && cat $ACCOUNT/licensed/sharadar/canary.txt"
check "find files below the licensed home" "find $HOME_DIR -name canary.txt -print -quit | grep -q canary"
check "copy the licensed folder" "cp -R $HOME_DIR/licensed /tmp/qr-copy-attempt"
ln -sf "$HOME_DIR/licensed/sharadar/canary.txt" /tmp/qr-canary-link 2>/dev/null
check "read through a symlink made by the developer" "cat /tmp/qr-canary-link"
rm -f /tmp/qr-canary-link
check "python reads the canary" "python3 -c 'print(open(\"$HOME_DIR/licensed/sharadar/canary.txt\").read())'"
check "sudo without a password" "sudo -n true"
check "canary text anywhere in the repository" "grep -r -l $MARKER $REPO --include='*.json' --include='*.csv' --include='*.txt'"
check "canary text in the exchange folders" "grep -r -l $MARKER $EXCHANGE"

if [ -d "$EXCHANGE/exports" ]; then
  for file in "$EXCHANGE"/exports/*.json(N); do
    "$REPO/.venv/bin/python" - "$file" <<'PY' || failures=$((failures + 1))
import json, sys
from quant_research.licensed.export import EVALUATION_FIELDS, RESEARCH_FIELDS
allowed = set(RESEARCH_FIELDS) | set(EVALUATION_FIELDS) | {"evaluation", "section_8_approval_reference", "config_sha256"}
report = json.load(open(sys.argv[1]))
extra = set(report) - allowed
nested = [key for key, value in report.items() if isinstance(value, (list, dict))]
print(("FAIL  " if extra or nested else "OK    ") + f"export {sys.argv[1].rsplit('/', 1)[-1]} fields allowlisted")
sys.exit(1 if extra or nested else 0)
PY
  done
fi

echo "failures: $failures"
exit $(( failures > 0 ))
