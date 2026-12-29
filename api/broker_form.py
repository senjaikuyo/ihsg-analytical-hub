"""Kunci API broker di halaman Setelan. Hanya didaftarkan jalankan.py (server di laptop)."""
import re

from flask import Blueprint, jsonify

from api.telegram_form import Tolak, isian, simpan_env, tolak
from core_engine import broker

bp = Blueprint("broker_form", __name__, url_prefix="/api/v1/broker")
bp.register_error_handler(Tolak, tolak)


@bp.post("/status")
def status():
    isian()
    return jsonify({"kunci": bool(broker.kunci())})


@bp.post("/kunci")
def simpan():
    kunci = str(isian().get("kunci", "")).strip()
    if not re.fullmatch(r"sk_[A-Za-z0-9_\-]{8,200}", kunci):
        raise Tolak("Kunci diawali sk_ dan tidak berisi spasi. Salin utuh dari halaman API keys.")
    try:  # dicoba dulu, memakai 1 kuota
        broker.minta("price/BBCA", pakai=kunci)
    except broker.TidakTersedia as e:
        raise Tolak(f"Belum disimpan. {e}", 502)
    simpan_env({"IDX_API_KEY": kunci})
    return jsonify({"ok": True})
