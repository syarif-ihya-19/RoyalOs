#!/usr/bin/env python3
"""royalosd: layanan root. Mengocok kartu, menyimpan hand, menghitung durasi, membatasi game."""
import json, os, socketserver, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import poker, classifier, limiter
from state import Store
from rpc import SOCK

NO_HAND_PERF = 10  # belum ada hand sama sekali -> perlakukan seperti High Card


class Engine:
    def __init__(self):
        self.lock = threading.RLock()
        self.store = Store()
        self.st = self.store.load()
        self.tick()

    def tick(self):
        with self.lock:
            now = time.time()
            ls = self.st.get("last_seen", now)
            if now < ls - 5:
                print("[royalos] jam sistem diundur terdeteksi; durasi tidak dimajukan", flush=True)
            h = self.st.get("hand")
            if h and not self.expired():
                h["elapsed"] += max(0.0, now - ls)  # jam dinding, tetap jalan saat mati
            self.st["last_seen"] = max(ls, now)
            self.store.save(self.st)

    def expired(self):
        h = self.st.get("hand")
        return bool(h) and h["elapsed"] >= h["hours"] * 3600

    def needs_session(self):
        return self.st.get("hand") is None or self.expired()

    def perf(self):
        h = self.st.get("hand")
        return poker.PERF[h["cat"]] if h else NO_HAND_PERF

    def status(self):
        h = self.st.get("hand")
        rem = max(0.0, h["hours"] - h["elapsed"] / 3600) if h else 0
        return {"ok": True, "needs_session": self.needs_session(), "perf": self.perf(),
                "hand": poker.HAND_NAMES[h["cat"]] if h else None, "remaining_h": round(rem, 2)}

    def handle(self, req):
        with self.lock:
            self.tick()
            cmd = req.get("cmd")
            if cmd == "status":
                return self.status()
            if cmd == "deal":
                if not self.needs_session():
                    return {"ok": False, "error": "hand masih berlaku"}
                if not self.st.get("pending"):
                    pairs, board = poker.deal()
                    self.st["pending"] = {"pairs": pairs, "board": board}
                    self.store.save(self.st)
                return {"ok": True, "pairs": self.st["pending"]["pairs"]}
            if cmd == "commit":
                p, hours = req.get("pair"), req.get("hours")
                pend = self.st.get("pending")
                if not self.needs_session() or not pend:
                    return {"ok": False, "error": "tidak ada sesi aktif"}
                if not (isinstance(p, int) and 0 <= p < 4 and isinstance(hours, int) and 1 <= hours <= 672):
                    return {"ok": False, "error": "input tidak valid (pasangan 0-3, durasi 1-672 jam)"}
                cat = poker.best_hand(pend["pairs"][p], pend["board"])
                self.st["hand"] = {"cat": cat, "start": time.time(), "hours": hours,
                                   "elapsed": 0.0, "penalty": False}
                self.st["pending"] = None
                self.store.save(self.st)
                return {"ok": True, "board": pend["board"], "hand": poker.HAND_NAMES[cat],
                        "perf": poker.PERF[cat], "hours": hours}
            return {"ok": False, "error": "perintah tidak dikenal"}


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            resp = ENGINE.handle(json.loads(self.rfile.readline(4096)))
        except Exception as e:
            resp = {"ok": False, "error": str(e)}
        self.wfile.write((json.dumps(resp) + "\n").encode())


def enforce_loop():
    prev = set()
    while True:
        try:
            with ENGINE.lock:
                ENGINE.tick()
                perf = ENGINE.perf()
            pids = classifier.game_pids()
            limiter.apply(pids, perf, prev)
            prev = pids
        except Exception as e:
            print("[royalos] loop error:", e, flush=True)
        time.sleep(3)


if __name__ == "__main__":
    ENGINE = Engine()
    limiter.setup()
    if os.path.exists(SOCK):
        os.unlink(SOCK)
    srv = socketserver.ThreadingUnixStreamServer(SOCK, Handler)
    os.chmod(SOCK, 0o666)
    threading.Thread(target=enforce_loop, daemon=True).start()
    print("[royalos] daemon siap", flush=True)
    srv.serve_forever()
