#!/bin/zsh
# Run by the person in their own Terminal, never by Claude Code: it needs an administrator password.
# Creates a hidden macOS account that alone can read licensed Sharadar files, and two exchange folders.
# See docs/SHARADAR_SECURE_ARCHITECTURE.md and docs/SHARADAR_SUBSCRIPTION_RUNBOOK.md.
set -euo pipefail

ACCOUNT=qrlicensed
HOME_DIR=/Users/$ACCOUNT
EXCHANGE=/Users/Shared/qr-exchange
DEVELOPER=$(id -un)

if id "$ACCOUNT" >/dev/null 2>&1; then
  echo "account $ACCOUNT already exists; nothing created"
else
  echo "Choose a password for $ACCOUNT when asked. Never type it into Claude Code."
  sudo sysadminctl -addUser "$ACCOUNT" -fullName "QR Licensed Data" -home "$HOME_DIR" -password -
  sudo dscl . create "/Users/$ACCOUNT" IsHidden 1
  sudo createhomedir -c -u "$ACCOUNT" >/dev/null
fi

sudo chmod 700 "$HOME_DIR"
sudo -u "$ACCOUNT" /bin/mkdir -p -m 700 "$HOME_DIR/licensed/sharadar" "$HOME_DIR/licensed/inputs" \
  "$HOME_DIR/licensed/out" "$HOME_DIR/licensed/logs" "$HOME_DIR/licensed/tmp"
sudo -u "$ACCOUNT" /bin/chmod 700 "$HOME_DIR/licensed"
sudo tmutil addexclusion -p "$HOME_DIR" || echo "Time Machine exclusion not set; exclude $HOME_DIR manually"

sudo /bin/mkdir -p "$EXCHANGE/inbox" "$EXCHANGE/exports"
sudo /usr/sbin/chown "$DEVELOPER":staff "$EXCHANGE/inbox"
sudo /bin/chmod 755 "$EXCHANGE/inbox"
sudo /usr/sbin/chown "$ACCOUNT":staff "$EXCHANGE/exports"
sudo /bin/chmod 755 "$EXCHANGE/exports"

echo "Canary: the licensed account writes a marker file that the developer account must not be able to read."
sudo -u "$ACCOUNT" /bin/sh -c "umask 077; printf 'QR_SYNTHETIC_%s\n' LICENSED_MARKER > $HOME_DIR/licensed/sharadar/canary.txt"
echo "done. Next: audit/sharadar_isolation_verify.sh as $DEVELOPER (it needs no password)."
