#!/usr/bin/env python3
"""Layar sesi poker RoyalOS (fullscreen, tkinter)."""
import os, sys, tkinter as tk
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rpc

SYM = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}
FELT, GOLD = "#0b3d2e", "#e8c15a"


def fmt(c):
    return ("10" if c[0] == "T" else c[0]) + SYM[c[1]]


def col(c):
    return "#c0152f" if c[1] in "hd" else "#111111"


class App:
    def __init__(self):
        st = rpc.call("status")
        if not st.get("needs_session"):
            sys.exit(0)
        self.pairs = rpc.call("deal")["pairs"]
        r = self.root = tk.Tk()
        r.title("RoyalOS")
        r.configure(bg=FELT)
        r.attributes("-fullscreen", True)
        try:
            r.attributes("-topmost", True)
        except tk.TclError:
            pass
        r.protocol("WM_DELETE_WINDOW", lambda: None)
        tk.Label(r, text="♠ ♥  ROYAL OS  ♦ ♣", font=("DejaVu Sans", 34, "bold"), bg=FELT, fg=GOLD).pack(pady=(30, 4))
        tk.Label(r, text="Pilih 1 pasang kartu, tentukan durasi taruhan (jam), lalu buka kartu tengah.",
                 font=("DejaVu Sans", 14), bg=FELT, fg="white").pack()
        row = tk.Frame(r, bg=FELT); row.pack(pady=24)
        self.sel = tk.IntVar(value=-1)
        self.radios = []
        for i, pr in enumerate(self.pairs):
            f = tk.Frame(row, bg=FELT, padx=18); f.pack(side="left")
            cards = tk.Frame(f, bg=FELT); cards.pack()
            for c in pr:
                tk.Label(cards, text=fmt(c), font=("DejaVu Sans", 34, "bold"), width=4, bg="white",
                         fg=col(c), relief="raised", bd=3).pack(side="left", padx=3)
            rb = tk.Radiobutton(f, text=f"Pilih pasangan {i + 1}", variable=self.sel, value=i, bg=FELT,
                                fg="white", selectcolor="#1d6b4f", font=("DejaVu Sans", 13),
                                activebackground=FELT, command=self.check)
            rb.pack(pady=6); self.radios.append(rb)
        tk.Label(r, text="Kartu tengah", font=("DejaVu Sans", 13), bg=FELT, fg=GOLD).pack()
        brow = tk.Frame(r, bg=FELT); brow.pack(pady=8)
        self.board = [tk.Label(brow, text="?", font=("DejaVu Sans", 30, "bold"), width=4, bg="#1d6b4f",
                               fg=GOLD, relief="sunken", bd=3) for _ in range(5)]
        for b in self.board:
            b.pack(side="left", padx=4)
        hf = tk.Frame(r, bg=FELT); hf.pack(pady=18)
        tk.Label(hf, text="Durasi taruhan (jam, 1-672):", font=("DejaVu Sans", 14), bg=FELT, fg="white").pack(side="left")
        self.hours = tk.StringVar()
        self.hours.trace_add("write", lambda *a: self.check())
        self.spin = tk.Spinbox(hf, from_=1, to=672, textvariable=self.hours, width=6, font=("DejaVu Sans", 16))
        self.spin.pack(side="left", padx=10)
        self.btn = tk.Button(r, text="Reveal Poker Hand", font=("DejaVu Sans", 18, "bold"), bg=GOLD,
                             state="disabled", command=self.reveal, padx=20, pady=6)
        self.btn.pack(pady=8)
        self.msg = tk.Label(r, text="", font=("DejaVu Sans", 20, "bold"), bg=FELT, fg="white")
        self.msg.pack(pady=10)

    def valid_hours(self):
        h = self.hours.get().strip()
        return int(h) if h.isdigit() and 1 <= int(h) <= 672 else None

    def check(self):
        ok = self.sel.get() >= 0 and self.valid_hours() is not None
        self.btn.config(state="normal" if ok else "disabled")

    def reveal(self):
        h, p = self.valid_hours(), self.sel.get()
        self.btn.config(state="disabled")
        res = rpc.call("commit", pair=p, hours=h)
        if not res.get("ok"):
            self.msg.config(text="Error: " + res.get("error", "?"), fg="#ff8080")
            return
        for lbl, c in zip(self.board, res["board"]):
            lbl.config(text=fmt(c), bg="white", fg=col(c), relief="raised")
        for rb in self.radios:
            rb.config(state="disabled")
        self.spin.config(state="disabled")
        self.msg.config(text=f"{res['hand']}  →  performa game {res['perf']}% selama {res['hours']} jam")
        self.btn.config(text="Lanjutkan ke Desktop", state="normal", command=self.root.destroy)


if __name__ == "__main__":
    App().root.mainloop()
