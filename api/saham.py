"""Rute data per saham: detail perusahaan dan harga untuk pantauan."""
import re
import threading
import time

import pandas as pd
import yfinance as yf
from flask import Blueprint, jsonify, request

from core_engine import riwayat, sumber_tv
from core_engine.ringkas import stochastic
from core_engine.strategy import analyze_strategy
from core_engine.ringkas import ringkas, unduh_harian

bp = Blueprint("saham", __name__)
KODE = re.compile(r"^[A-Z0-9]{4,6}$")
_cache = {}
_menyegarkan = set()
BASI = 3600  # simpanan yang lewat umur masih dipakai selama ini sambil diambil ulang di belakang


def cache(kunci, umur, buat):
    simpanan = _cache.get(kunci)
    usia = time.time() - simpanan[0] if simpanan else None
    if usia is not None and usia < umur:
        return simpanan[1]

    def ambil():
        nilai = buat()
        _cache[kunci] = (time.time(), nilai)
        return nilai
    if usia is None or usia >= umur + BASI:
        return ambil()
    if kunci not in _menyegarkan:
        _menyegarkan.add(kunci)

        def segarkan():
            try:
                ambil()
            except Exception as e:  # sumber luar gagal: pakai simpanan lama dulu
                print(f"segarkan {kunci[0]}: {type(e).__name__}")
            finally:
                _menyegarkan.discard(kunci)
        threading.Thread(target=segarkan, daemon=True).start()
    return simpanan[1]


def angka(x):
    return None if x is None or pd.isna(x) else float(x)


def tabel(df, peta, tahun=4):
    if df is None or df.empty:
        return []
    return [{"tahun": kolom.year, **{nama: angka(df.at[baris, kolom]) if baris in df.index else None
                                    for nama, baris in peta.items()}}
            for kolom in list(df.columns)[:tahun]]


def detail(kode):
    if sumber_tv.aktif():
        return sumber_tv.detail(kode)
    t = yf.Ticker(f"{kode}.JK")
    info = t.info
    if not info.get("longName"):
        raise LookupError(kode)
    dividen = t.dividends
    return {
        "kode": kode,
        "nama": info.get("longName"),
        "sektor": info.get("sector"),
        "industri": info.get("industry"),
        "profil": info.get("longBusinessSummary"),
        "situs": info.get("website"),
        "mata_uang": info.get("financialCurrency"),
        "kapitalisasi": info.get("marketCap"),
        "per": angka(info.get("trailingPE")),
        "pbv": angka(info.get("priceToBook")),
        "roe": angka(info.get("returnOnEquity")),
        "yield": angka(info.get("dividendYield")),
        "laba_rugi": tabel(t.income_stmt, {"pendapatan": "Total Revenue", "laba": "Net Income"}),
        "neraca": tabel(t.balance_sheet, {"aset": "Total Assets", "ekuitas": "Stockholders Equity", "utang": "Total Debt"}),
        "dividen": [{"tanggal": d.strftime("%Y-%m-%d"), "per_saham": float(v)} for d, v in dividen.tail(6).items()][::-1],
    }


@bp.get("/api/v1/saham/<kode>")
def rute_detail(kode):
    kode = kode.upper()
    if not KODE.match(kode):
        return jsonify({"pesan": "Kode saham tidak sah"}), 400
    try:
        return jsonify(cache(("detail", kode), 6 * 3600, lambda: detail(kode)))
    except LookupError:
        return jsonify({"pesan": "Saham tidak ditemukan di Yahoo Finance"}), 404
    except Exception as e:  # yfinance bisa gagal dengan banyak cara
        print(f"detail {kode}: {e}")
        return jsonify({"pesan": "Gagal mengambil data dari Yahoo Finance"}), 502


@bp.get("/api/v1/saham/<kode>/skor")
def rute_skor(kode):
    """Skor strategi dan alasannya, dari riwayat harga yang sudah tersimpan."""
    data = riwayat.baca()
    entri = data and data["saham"].get(kode.upper())
    if not entri or len(entri[1]) < 50:
        return jsonify({"pesan": "Riwayat harga belum cukup untuk menghitung skor."}), 404
    from core_engine.sinyal import hari_ini
    skor = analyze_strategy(entri[1])
    strategi, pola = hari_ini(entri[1], kode.upper(), skor["bsjp"]["score"])
    return jsonify({**skor, "stoch": stochastic(entri[1]), "sinyal": strategi, "pola": pola})


@bp.get("/api/v1/harga")
def rute_harga():
    kode = tuple(sorted({k for k in request.args.get("kode", "").upper().split(",") if KODE.match(k)}))[:50]
    if not kode:
        return jsonify({})
    def harian():
        if not sumber_tv.aktif():
            return unduh_harian(kode)
        data = riwayat.baca()  # sudah diperbarui sinkron tiap 5 menit
        return {k: data["saham"][k][1] for k in kode if data and k in data["saham"] and len(data["saham"][k][1]) >= 2}
    try:
        return jsonify(cache(("harga", kode), 110, lambda: {k: ringkas(df) for k, df in harian().items()}))
    except Exception as e:
        print(f"harga: {e}")
        return jsonify({"pesan": "Gagal mengambil harga"}), 502
