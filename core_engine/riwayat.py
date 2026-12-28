"""Riwayat harian semua saham, disimpan scripts/ambil_screener.py untuk dipakai rumus."""
import os
import pickle
from pathlib import Path

# File ini dibuat sendiri oleh skrip di laptop ini; jangan diisi dengan file dari luar.
FILE = Path(__file__).resolve().parent.parent / ".data" / "harian.pkl"
_ingat = {"umur": None, "isi": None}


def simpan(isi):
    """isi: {"tanggal", "diperbarui", "penuh", "aktif": set, "saham": {kode: (nama, DataFrame)}}"""
    FILE.parent.mkdir(exist_ok=True)
    sementara = FILE.with_suffix(".baru")
    with sementara.open("wb") as f:
        pickle.dump(isi, f)
    os.replace(sementara, FILE)


def _buka():
    if not FILE.exists():
        return None
    with FILE.open("rb") as f:
        return pickle.load(f)


def baca():
    """Bentuk lengkap, atau None bila belum ada atau masih bentuk lama (perlu diambil ulang)."""
    isi = _buka()
    return isi if isi and "aktif" in isi else None


def muat():
    """(tanggal, [Saham]) untuk saham yang tampil di screener, atau None."""
    from core_engine.rumus import Saham
    if not FILE.exists():
        return None
    umur = FILE.stat().st_mtime
    if _ingat["umur"] != umur:
        data = _buka()  # bentuk lama tetap dipakai sampai diganti, supaya rumus tidak sempat mati
        aktif = data.get("aktif", data["saham"])
        _ingat.update(umur=umur, isi=(data["tanggal"], [Saham(k, n, df) for k, (n, df) in data["saham"].items() if k in aktif]))
    return _ingat["isi"]
