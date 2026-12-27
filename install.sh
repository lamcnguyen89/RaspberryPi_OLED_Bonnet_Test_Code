#!/usr/bin/env bash
set -euo pipefail

INSTALL_DIR="/opt/oled-bonnet-test"
SERVICE_NAME="oled-bonnet-test.service"
SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"

if [[ "${EUID}" -ne 0 ]]; then
    echo "Run this installer with sudo: sudo $0" >&2
    exit 1
fi

if [[ ! -e /dev/i2c-1 ]]; then
    echo "I2C is not enabled (/dev/i2c-1 is missing)." >&2
    echo "Enable I2C with 'sudo raspi-config' > Interface Options > I2C, reboot, then rerun this installer." >&2
    exit 1
fi

apt-get update
apt-get install -y python3-pil python3-venv

install -d "$INSTALL_DIR"
install -m 0644 "$SCRIPT_DIR/oled_bonnet_test.py" "$INSTALL_DIR/oled_bonnet_test.py"
install -m 0644 "$SCRIPT_DIR/requirements.txt" "$INSTALL_DIR/requirements.txt"
python3 -m venv --system-site-packages "$INSTALL_DIR/venv"
"$INSTALL_DIR/venv/bin/python" -m pip install --upgrade pip
"$INSTALL_DIR/venv/bin/python" -m pip install -r "$INSTALL_DIR/requirements.txt"

install -m 0644 "$SCRIPT_DIR/$SERVICE_NAME" "/etc/systemd/system/$SERVICE_NAME"
systemctl daemon-reload
systemctl enable --now "$SERVICE_NAME"

echo "Installed and started $SERVICE_NAME."
echo "View status: sudo systemctl status $SERVICE_NAME"
echo "View logs:   sudo journalctl -u $SERVICE_NAME -f"
