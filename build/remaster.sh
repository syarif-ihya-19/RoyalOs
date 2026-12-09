#!/usr/bin/env bash
# Remaster ISO Ubuntu-family (single filesystem.squashfs, mis. Xubuntu 22.04.x) menjadi RoyalOS.
# Pemakaian: sudo ./build/remaster.sh xubuntu-22.04.5-desktop-amd64.iso RoyalOS.iso
set -euo pipefail
[ "$EUID" -eq 0 ] || { echo "Jalankan dengan sudo"; exit 1; }
ISO_IN="${1:?Pemakaian: sudo $0 <iso-asli> [RoyalOS.iso]}"
ISO_OUT="${2:-RoyalOS.iso}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${WORK:-/var/tmp/royalos-build}"
COMP="${SQ_COMP:-xz}"   # pakai SQ_COMP=gzip untuk build cepat saat uji coba

apt-get install -y xorriso squashfs-tools rsync
rm -rf "$WORK"; mkdir -p "$WORK/iso" "$WORK/rootfs"
R="$WORK/rootfs"

echo "[1/6] Ekstrak ISO"
xorriso -osirrox on -indev "$ISO_IN" -extract / "$WORK/iso" >/dev/null 2>&1
chmod -R u+w "$WORK/iso"
SQ="$WORK/iso/casper/filesystem.squashfs"
[ -f "$SQ" ] || { echo "ERROR: casper/filesystem.squashfs tidak ada (ISO berlapis, mis. Ubuntu 24.04). Pakai Xubuntu/Ubuntu 22.04."; exit 1; }

echo "[2/6] Bongkar squashfs"
unsquashfs -f -d "$R" "$SQ" >/dev/null

echo "[3/6] Masuk chroot & pasang RoyalOS"
cleanup() { for m in dev/pts dev run sys proc; do umount -lf "$R/$m" 2>/dev/null || true; done; }
trap cleanup EXIT
mount --bind /dev "$R/dev"; mount --bind /dev/pts "$R/dev/pts"
mount -t proc proc "$R/proc"; mount -t sysfs sys "$R/sys"; mount --bind /run "$R/run"
mv "$R/etc/resolv.conf" "$R/etc/resolv.conf.royalos-bak" 2>/dev/null || true
cp /etc/resolv.conf "$R/etc/resolv.conf"
mkdir -p "$R/tmp/payload"
cp -a "$HERE/payload/." "$R/tmp/payload/"
cp "$HERE/build/chroot-setup.sh" "$R/tmp/chroot-setup.sh"
chroot "$R" /bin/bash /tmp/chroot-setup.sh
chroot "$R" dpkg-query -W --showformat='${Package}\t${Version}\n' > "$WORK/iso/casper/filesystem.manifest"
rm -f "$R/etc/resolv.conf"; mv "$R/etc/resolv.conf.royalos-bak" "$R/etc/resolv.conf" 2>/dev/null || true
cleanup; trap - EXIT

echo "[4/6] Bangun ulang squashfs ($COMP) - butuh beberapa menit"
rm -f "$SQ"
mksquashfs "$R" "$SQ" -comp "$COMP" -noappend >/dev/null
printf '%s' "$(du -sx --block-size=1 "$R" | cut -f1)" > "$WORK/iso/casper/filesystem.size"

echo "[5/6] Perbarui md5sum"
( cd "$WORK/iso" && find . -type f -not -name md5sum.txt -not -path './isolinux/boot.cat' -print0 | xargs -0 md5sum > md5sum.txt )

echo "[6/6] Bangun ISO bootable (BIOS+UEFI, replay boot asli)"
rm -f "$ISO_OUT"
xorriso -indev "$ISO_IN" -outdev "$ISO_OUT" -volid "ROYALOS" -boot_image any replay \
  -overwrite on \
  -map "$WORK/iso/casper/filesystem.squashfs" /casper/filesystem.squashfs \
  -map "$WORK/iso/casper/filesystem.manifest" /casper/filesystem.manifest \
  -map "$WORK/iso/casper/filesystem.size" /casper/filesystem.size \
  -map "$WORK/iso/md5sum.txt" /md5sum.txt \
  -commit
echo "SELESAI: $ISO_OUT ($(du -h "$ISO_OUT" | cut -f1))"
