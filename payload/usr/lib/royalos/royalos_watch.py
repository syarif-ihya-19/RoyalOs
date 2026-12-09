#!/usr/bin/env python3
"""Pemantau sesi pengguna: memicu layar poker saat login, unlock, dan resume dari sleep."""
import os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rpc


def maybe():
    try:
        if rpc.call("status").get("needs_session"):
            subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "royalos_session.py")])
    except Exception as e:
        print("[royalos-watch]", e, flush=True)


def main():
    time.sleep(3)
    maybe()  # boot / login
    p = subprocess.Popen(["dbus-monitor", "--system",
                          "type='signal',interface='org.freedesktop.login1.Session'",
                          "type='signal',interface='org.freedesktop.login1.Manager'"],
                         stdout=subprocess.PIPE, text=True)
    expect = False
    for line in p.stdout:
        if "member=Unlock" in line:
            maybe()
        elif "member=PrepareForSleep" in line:
            expect = True
        elif expect and "boolean" in line:
            expect = False
            if "false" in line:  # resume
                maybe()


if __name__ == "__main__":
    main()
