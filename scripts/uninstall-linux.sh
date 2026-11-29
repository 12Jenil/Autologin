#!/usr/bin/env bash
set -euo pipefail
systemctl --user disable --now fortinet-autologin.service || true
rm -f "$HOME/.config/systemd/user/fortinet-autologin.service"
systemctl --user daemon-reload
echo "Removed."
