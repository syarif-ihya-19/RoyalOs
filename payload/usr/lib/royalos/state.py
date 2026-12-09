"""Penyimpanan status terenkripsi (Fernet) milik root. Rusak/dihapus => penalti High Card 24 jam."""
import json, os, time
from cryptography.fernet import Fernet, InvalidToken

DIR = os.environ.get("ROYALOS_DIR", "/var/lib/royalos")
KEY = os.path.join(DIR, "key")
DATA = os.path.join(DIR, "state.bin")
PENALTY_HOURS = 24


class Store:
    def __init__(self):
        os.makedirs(DIR, mode=0o700, exist_ok=True)

    @staticmethod
    def _write(path, data):
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)

    @staticmethod
    def _fresh():
        return {"hand": None, "pending": None, "last_seen": time.time()}

    @staticmethod
    def _penalty():
        now = time.time()
        print("[royalos] status rusak/dihapus -> penalti High Card 24 jam", flush=True)
        return {"hand": {"cat": 0, "start": now, "hours": PENALTY_HOURS,
                         "elapsed": 0.0, "penalty": True},
                "pending": None, "last_seen": now}

    def load(self):
        has_key, has_data = os.path.exists(KEY), os.path.exists(DATA)
        if not has_key:
            self._write(KEY, Fernet.generate_key())
            return self._penalty() if has_data else self._fresh()
        if not has_data:
            return self._penalty()
        try:
            with open(KEY, "rb") as f:
                fer = Fernet(f.read())
            with open(DATA, "rb") as f:
                return json.loads(fer.decrypt(f.read()))
        except (InvalidToken, ValueError, OSError):
            return self._penalty()

    def save(self, st):
        with open(KEY, "rb") as f:
            fer = Fernet(f.read())
        self._write(DATA, fer.encrypt(json.dumps(st).encode()))
