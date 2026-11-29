#!/usr/bin/env bash
# Installs Fortinet AutoLogin as a systemd *user* service (Linux).
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UNIT_DIR="$HOME/.config/systemd/user"
UNIT="$UNIT_DIR/fortinet-autologin.service"

python3 -m venv "$REPO_DIR/.venv"
"$REPO_DIR/.venv/bin/pip" install -q -r "$REPO_DIR/requirements.txt"

mkdir -p "$UNIT_DIR"
cat > "$UNIT" <<UNITEOF
[Unit]
Description=Fortinet Captive Portal AutoLogin
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=$REPO_DIR
ExecStart=$REPO_DIR/.venv/bin/python -u $REPO_DIR/autologin.py
Restart=always
RestartSec=10

[Install]
WantedBy=default.target
UNITEOF

systemctl --user daemon-reload
systemctl --user enable --now fortinet-autologin.service

echo "Installed and started."
echo "Status : systemctl --user status fortinet-autologin"
echo "Logs   : $REPO_DIR/fortinet_autologin.log"
echo "Tip    : run 'loginctl enable-linger $USER' to start at boot, before login."
