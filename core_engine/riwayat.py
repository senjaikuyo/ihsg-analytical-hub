"""Riwayat harian semua saham, disimpan scripts/ambil_screener.py untuk dipakai rumus."""
import pickle
from pathlib import Path

# File ini dibuat sendiri oleh skrip di laptop ini; jangan diisi dengan file dari luar.
FILE = Path(__file__).resolve().parent.parent / ".data" / "harian.pkl"
_ingat = {"umur": None, "isi": None}


def simpan(tanggal, saham):
    """saham: {kode: (nama, DataFrame harian)}"""
    FILE.parent.mkdir(exist_ok=True)
    with FILE.open("wb") as f:
        pickle.dump({"tanggal": tanggal, "saham": saham}, f)


def muat():
    from core_engine.rumus import Saham
    if not FILE.exists():
        return None
    umur = FILE.stat().st_mtime
    if _ingat["umur"] != umur:
        with FILE.open("rb") as f:
            data = pickle.load(f)
        _ingat.update(umur=umur, isi=(data["tanggal"], [Saham(k, n, df) for k, (n, df) in data["saham"].items()]))
    return _ingat["isi"]
