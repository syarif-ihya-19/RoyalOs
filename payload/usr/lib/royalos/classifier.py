"""Klasifikasi aktivitas game vs kerja (berbasis skor aturan, berjalan lokal).
Aturan 1.5.6: ragu / tidak dikenali => kerja (tidak dibatasi)."""
import os

KNOWN_GAMES = ("supertuxkart", "xonotic", "0ad", "luanti", "minetest", "retroarch",
               "openarena", "warzone2100", "speed-dreams", "gamescope", "royalos-fakegame")
HINTS = ("steamapps/common", "proton", "lutris", "wine", "heroic")
WORK_APPS = {"code", "firefox", "chrome", "chromium", "blender", "gimp", "soffice.bin",
             "libreoffice", "gcc", "g++", "java", "javac", "node", "cmake", "ninja",
             "ffmpeg", "obs", "kdenlive", "inkscape", "gnome-terminal", "xfce4-terminal"}
GAME_THRESHOLD = 3
SELF = os.getpid()


def _read(path):
    try:
        with open(path, "rb") as f:
            return f.read().decode(errors="ignore")
    except OSError:
        return ""


def score(pid):
    comm = _read(f"/proc/{pid}/comm").strip().lower()
    cmd = _read(f"/proc/{pid}/cmdline").replace("\0", " ").lower()
    if not cmd or comm in WORK_APPS:
        return -5 if comm in WORK_APPS else 0
    try:
        exe = os.readlink(f"/proc/{pid}/exe").lower()
    except OSError:
        exe = ""
    s = 0
    if any(k in cmd or k in comm for k in KNOWN_GAMES):
        s += 3
    s += 2 * min(2, sum(1 for h in HINTS if h in cmd or h in exe))
    if s >= 1:  # cek pustaka grafis hanya untuk kandidat
        maps = _read(f"/proc/{pid}/maps")
        if any(k in maps for k in ("libvulkan", "dxvk", "vkd3d")):
            s += 1
    return s


def game_pids():
    pids = set()
    for name in os.listdir("/proc"):
        if name.isdigit() and int(name) not in (1, SELF):
            if score(int(name)) >= GAME_THRESHOLD:
                pids.add(int(name))
    return pids
