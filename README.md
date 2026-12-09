# RoyalOS - Panduan Cepat

## Jalur A (disarankan dulu): uji di VM tanpa build ISO
1. Buat VM VirtualBox dari Xubuntu 22.04.5 (4 GB RAM, 2 CPU, 25 GB disk, Graphics VMSVGA 128 MB).
2. Salin folder RoyalOS ke VM, lalu: `sudo ./build/install-dev.sh`
3. Logout lalu login -> layar poker muncul.
4. Buka "RoyalOS Demo Game" (atau `royalos-fakegame`) dan lihat angka FPS turun sesuai hand.

## Jalur B: build ISO RoyalOS (di Ubuntu/Xubuntu host atau VM, butuh internet + ~20 GB kosong)
    sudo ./build/remaster.sh xubuntu-22.04.5-desktop-amd64.iso RoyalOS.iso
Cepat untuk uji coba: `SQ_COMP=gzip sudo -E ./build/remaster.sh ...`
Lalu boot RoyalOS.iso di VirtualBox (Live/Try, atau Install ke disk agar status hand persisten).

## Perintah berguna
- Status daemon : `systemctl status royalosd` / `journalctl -u royalosd -f`
- Reset uji     : `sudo systemctl stop royalosd && sudo rm -rf /var/lib/royalos && sudo systemctl start royalosd`
- Tes mesin poker: `python3 tests/test_poker.py`
