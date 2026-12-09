import json, os, socket
SOCK = os.environ.get("ROYALOS_SOCK", "/run/royalos.sock")


def call(cmd, **kw):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(5)
    s.connect(SOCK)
    s.sendall((json.dumps({"cmd": cmd, **kw}) + "\n").encode())
    data = s.makefile("rb").readline()
    s.close()
    return json.loads(data)
