"""Rute kripto dan emas."""
from concurrent.futures import ThreadPoolExecutor

from flask import Blueprint, jsonify

from api.saham import cache
from core_engine import pasar_lain

bp = Blueprint("pasar_lain", __name__)


def kripto():
    def satu(koin):
        try:
            return {"kode": koin, "nama": pasar_lain.KRIPTO[koin], **pasar_lain.keadaan(koin)}
        except Exception as e:  # satu koin gagal tidak membatalkan yang lain
            print(f"kripto {koin}: {type(e).__name__}")
    with ThreadPoolExecutor(5) as kolam:
        hasil = [x for x in kolam.map(satu, pasar_lain.KRIPTO) if x]
    if not hasil:
        raise RuntimeError("kosong")
    return hasil


def emas():
    d = {"kode": "XAUUSD", "nama": "Emas", **pasar_lain.keadaan("PAXG")}
    try:
        d.update(pasar_lain.harga_emas())
    except Exception as e:  # harga PAXG tetap dipakai
        print(f"xauusd: {type(e).__name__}")
    return [d]


@bp.get("/api/v1/pasar/<jenis>")
def rute(jenis):
    buat = {"kripto": kripto, "emas": emas}.get(jenis)
    if not buat:
        return jsonify({"pesan": "Pasar tidak dikenal"}), 404
    try:
        return jsonify(cache(("pasar", jenis), 300, buat))
    except Exception as e:
        print(f"{jenis}: {type(e).__name__}: {e}")
        return jsonify({"pesan": "Gagal mengambil harga. Coba lagi sebentar."}), 502
