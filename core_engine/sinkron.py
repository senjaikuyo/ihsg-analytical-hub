"""Sinkron otomatis selama server laptop menyala."""
import threading
import time
from datetime import datetime, timedelta

from core_engine import riwayat
from scripts import ambil_asing
from scripts.ambil_screener import WIB, perbarui

JEDA_BURSA = timedelta(minutes=10)
JEDA_ASING = timedelta(hours=3)

keadaan = {"diperbarui": None, "tanggal": None, "asing": None, "galat": None}


def perlu(sekarang, data):
    """'penuh', 'ringan', atau None."""
    if data is None:
        return "penuh"
    penuh, baru = (datetime.fromisoformat(data[k]) for k in ("penuh", "diperbarui"))
    hari_bursa = sekarang.weekday() < 5  # hari libur bursa ikut diperiksa; hasilnya sama saja
    tutup = sekarang.replace(hour=16, minute=30, second=0, microsecond=0)
    if sekarang - penuh > timedelta(hours=20) or (hari_bursa and sekarang >= tutup and penuh < tutup):
        return "penuh"
    if hari_bursa and "08:55" <= sekarang.strftime("%H:%M") < "16:30" and sekarang - baru >= JEDA_BURSA:
        return "ringan"
    return None


def catat():
    data = riwayat.baca()
    if data:
        keadaan.update(diperbarui=data["diperbarui"], tanggal=data["tanggal"])
    return data


def putaran(asing_terakhir):
    sekarang = datetime.now(WIB)
    if asing_terakhir is None or sekarang - asing_terakhir >= JEDA_ASING:
        ambil_asing.perbarui()
        asing_terakhir = sekarang
        keadaan["asing"] = sekarang.isoformat(timespec="seconds")
    jenis = perlu(sekarang, catat())
    if jenis:
        perbarui(penuh=jenis == "penuh")
        catat()
    return asing_terakhir


def jalan():
    asing_terakhir = None
    catat()
    while True:
        jeda = 60
        try:
            asing_terakhir = putaran(asing_terakhir)
            keadaan["galat"] = None
        except Exception as e:  # jaringan dan sumber luar bisa gagal; dicoba lagi
            print(f"sinkron: {e}", flush=True)
            keadaan["galat"] = str(e)
            jeda = 300
        time.sleep(jeda)


def mulai():
    threading.Thread(target=jalan, daemon=True).start()
