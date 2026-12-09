"""Pembatas CPU lewat cgroup v2 (cpu.max). GPU/frame-limiter = pengembangan lanjutan."""
import os

ROOT = "/sys/fs/cgroup"
CG = os.path.join(ROOT, os.environ.get("ROYALOS_CG", "royalos"))


def _w(path, val):
    try:
        with open(path, "w") as f:
            f.write(val)
        return True
    except OSError:
        return False


def setup():
    _w(os.path.join(ROOT, "cgroup.subtree_control"), "+cpu")
    try:
        os.makedirs(CG, exist_ok=True)
    except OSError as e:
        print("[royalos] gagal membuat cgroup:", e, flush=True)


def apply(pids, perf, prev):
    ncpu = os.cpu_count() or 1
    quota = "max 100000" if perf >= 100 else f"{max(1000, int(100000 * ncpu * perf / 100))} 100000"
    _w(os.path.join(CG, "cpu.max"), quota)
    for pid in pids:
        _w(os.path.join(CG, "cgroup.procs"), str(pid))
    for pid in prev - pids:  # sudah bukan game -> kembalikan ke performa penuh
        _w(os.path.join(ROOT, "cgroup.procs"), str(pid))
