#!/usr/bin/env bash
# Pasang RoyalOS langsung ke VM Ubuntu/Xubuntu yang sudah jalan (iterasi cepat, tanpa build ISO).
set -euo pipefail
[ "$EUID" -eq 0 ] || { echo "Jalankan dengan sudo"; exit 1; }
HERE="$(cd "$(dirname "$0")/.." && pwd)"
apt-get update && apt-get install -y python3-tk python3-cryptography dbus-bin htop
cp -a "$HERE/payload/." /
chmod +x /usr/bin/royalos-fakegame /usr/lib/royalos/*.py
systemctl daemon-reload && systemctl enable --now royalosd.service
echo "Terpasang. Logout/login (atau jalankan: python3 /usr/lib/royalos/royalos_watch.py) untuk memicu sesi poker."
echo "Reset status uji: sudo systemctl stop royalosd && sudo rm -rf /var/lib/royalos && sudo systemctl start royalosd"
