#!/bin/bash
# Dijalankan DI DALAM chroot oleh remaster.sh
set -e
export DEBIAN_FRONTEND=noninteractive HOME=/root LC_ALL=C
apt-get update
apt-get install -y python3-tk python3-cryptography dbus-bin htop
cp -a /tmp/payload/. /
chmod +x /usr/bin/royalos-fakegame /usr/lib/royalos/*.py
systemctl enable royalosd.service 2>/dev/null || \
  ln -sf /etc/systemd/system/royalosd.service /etc/systemd/system/multi-user.target.wants/royalosd.service
# Branding
sed -i --follow-symlinks -e 's/^NAME=.*/NAME="RoyalOS"/' \
  -e 's/^PRETTY_NAME=.*/PRETTY_NAME="RoyalOS 1.0 (Ubuntu base)"/' /etc/os-release
echo "RoyalOS" > /etc/hostname
apt-get clean
rm -rf /var/lib/apt/lists/* /tmp/payload /tmp/chroot-setup.sh
