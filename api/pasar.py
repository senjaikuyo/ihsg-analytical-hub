"""Rute pasar: indeks global, obligasi, berita, rumus screener, dan broker summary."""
import csv
import html
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import yfinance as yf
from flask import Blueprint, jsonify, request

from api.saham import KODE, cache
from core_engine import sumber_tv
from core_engine import alasan, broker, kanal_publik, riwayat, sebutan
from core_engine.ringkas import tambal
from core_engine.rumus import SalahRumus, susun

bp = Blueprint("pasar", __name__)
WIB = timezone(timedelta(hours=7))

INDEKS = [("^GSPC", "S&P 500", "Amerika"), ("^DJI", "Dow Jones", "Amerika"), ("^IXIC", "Nasdaq", "Amerika"),
          ("^N225", "Nikkei 225", "Asia"), ("^HSI", "Hang Seng", "Asia"), ("^STI", "Straits Times", "Asia"),
          ("^KS11", "KOSPI", "Asia"), ("^FTSE", "FTSE 100", "Eropa"), ("^GDAXI", "DAX", "Eropa")]
SBN = [1, 3, 5, 10, 15, 20, 30]
PEMBANDING = [("US02Y", "US Treasury 2 tahun", "Amerika Serikat"), ("US10Y", "US Treasury 10 tahun", "Amerika Serikat"),
              ("JP10Y", "Obligasi Jepang 10 tahun", "Jepang"), ("MY10Y", "Obligasi Malaysia 10 tahun", "Malaysia"),
              ("IN10Y", "Obligasi India 10 tahun", "India")]
RSS = [("CNBC Indonesia", "https://www.cnbcindonesia.com/market/rss"),
       ("Antara", "https://www.antaranews.com/rss/ekonomi-bursa.xml"),
       ("Kontan", "https://investasi.kontan.co.id/rss"),
       ("IDX Channel", "https://www.idxchannel.com/rss/market-news")]


def unduh(url, batas=3_000_000):
    permintaan = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(permintaan, timeout=20) as r:
        return r.read(batas)


def gagal(pesan, status=502):
    return jsonify({"pesan": pesan}), status


def global_():
    if sumber_tv.aktif():
        return sumber_tv.indeks_dunia(INDEKS)
    data = yf.download([s for s, _, _ in INDEKS], period="2mo", interval="1d", group_by="ticker",
                       auto_adjust=False, progress=False)
    bingkai = tambal(data, [s for s, _, _ in INDEKS])
    hasil = []
    for simbol, nama, wilayah in INDEKS:
        tutup = bingkai[simbol]["Close"].dropna().tail(24) if simbol in bingkai else []
        if len(tutup) < 2:
            continue
        hasil.append({"nama": nama, "wilayah": wilayah, "nilai": float(tutup.iloc[-1]),
                      "persen": float((tutup.iloc[-1] / tutup.iloc[-2] - 1) * 100),
                      "tanggal": tutup.index[-1].strftime("%Y-%m-%d"), "deret": [round(float(x), 2) for x in tutup]})
    if not hasil:
        raise RuntimeError("kosong")
    return hasil


def yield_(simbol):
    try:
        d = json.loads(unduh(f"https://scanner.tradingview.com/symbol?symbol=TVC:{simbol}&fields=close,change_abs", 10_000))
        return {"yld": float(d["close"]), "bps": round(float(d.get("change_abs") or 0) * 100, 1)}
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"yield {simbol}: {e}")
        return None


def obligasi():
    simbol = [f"ID{n:02d}Y" for n in SBN] + [s for s, _, _ in PEMBANDING]
    with ThreadPoolExecutor(6) as kolam:
        nilai = dict(zip(simbol, kolam.map(yield_, simbol)))
    sbn = [{"tenor": n, "nama": f"SBN {n} tahun", "negara": "Indonesia", **v}
           for n in SBN if (v := nilai[f"ID{n:02d}Y"])]
    lain = [{"nama": nama, "negara": negara, **v} for s, nama, negara in PEMBANDING if (v := nilai[s])]
    if not sbn:
        raise RuntimeError("kosong")
    return {"sbn": sbn, "pembanding": lain, "diambil": datetime.now(WIB).strftime("%H.%M")}


def bersih(teks, batas):
    teks = html.unescape(re.sub(r"<[^>]*>", " ", html.unescape(teks or "")))
    teks = " ".join(teks.split())
    return teks if len(teks) <= batas else teks[:batas].rsplit(" ", 1)[0] + "..."


def umpan(sumber, url):
    try:
        akar = ET.fromstring(unduh(url).strip())
    except (OSError, ET.ParseError) as e:
        print(f"rss {sumber}: {e}")
        return []
    hasil = []
    for item in akar.iter("item"):
        tautan = (item.findtext("link") or "").strip()
        try:
            waktu = parsedate_to_datetime(item.findtext("pubDate"))
            waktu = waktu if waktu.tzinfo else waktu.replace(tzinfo=WIB)
        except (TypeError, ValueError):
            continue
        judul = bersih(item.findtext("title"), 200)
        if judul and tautan.startswith("https://"):
            hasil.append({"sumber": sumber, "judul": judul, "ringkas": bersih(item.findtext("description"), 220),
                          "tautan": tautan, "waktu": waktu.astimezone(WIB).isoformat()})
    return hasil[:20]


def berita():
    with ThreadPoolExecutor(4) as kolam:
        semua = [b for daftar in kolam.map(lambda x: umpan(*x), RSS) for b in daftar]
    if not semua:
        raise RuntimeError("kosong")
    return sorted(semua, key=lambda b: b["waktu"], reverse=True)[:60]


def rute_cache(nama, umur, buat, pesan):
    try:
        return jsonify(cache((nama,), umur, buat))
    except Exception as e:  # sumber luar bisa gagal dengan banyak cara
        print(f"{nama}: {e}")
        return gagal(pesan)


@bp.get("/api/v1/global")
def rute_global():
    return rute_cache("global", 300, global_, "Gagal mengambil indeks dari Yahoo Finance.")


@bp.get("/api/v1/obligasi")
def rute_obligasi():
    return rute_cache("obligasi", 300, obligasi, "Gagal mengambil imbal hasil dari TradingView.")


@bp.get("/api/v1/berita")
def rute_berita():
    return rute_cache("berita", 300, berita, "Gagal mengambil berita.")


@bp.post("/api/v1/rumus")
def rute_rumus():
    isi = request.get_json(silent=True) or {}
    try:
        uji = susun(str(isi.get("rumus", "")))
        data = riwayat.muat()
        if not data:
            return gagal("Riwayat harga sedang disiapkan. Coba lagi satu atau dua menit.", 503)
        tanggal, saham = data
        return jsonify({"tanggal": tanggal, "diperiksa": len(saham), "cocok": [s.kode for s in saham if uji(s)]})
    except SalahRumus as e:
        return gagal(str(e), 400)


@bp.get("/api/v1/bandar/<kode>")
def rute_bandar(kode):
    kode = kode.upper()
    hari = request.args.get("hari", "1")
    if not KODE.match(kode) or hari not in ("1", "5", "20"):
        return gagal("Permintaan tidak sah.", 400)
    data = riwayat.muat()
    saham = next((s for s in data[1] if s.kode == kode), None) if data else None
    # Data broker hari ini baru lengkap setelah bursa tutup; sebelum pukul 18 WIB pakai hari sebelumnya.
    kini = datetime.now(WIB)
    batas = kini.date() if kini.hour >= 18 else kini.date() - timedelta(days=1)
    sesi = [t.date() for t in saham.bingkai("D").index if t.date() <= batas][-int(hari):] if saham else [batas]

    if not broker.kunci():  # jangan disimpan di cache, supaya langsung jalan setelah kunci diisi
        return gagal("Kunci API broker belum diisi. Isi di Setelan.", 503)

    def coba():
        try:
            hasil = broker.ambil(kode, sesi[0], sesi[-1])
            # Cocokkan dengan volume Yahoo pada tanggal yang benar-benar dikirim penyedia.
            if saham and hasil["mulai"] and hasil["akhir"]:
                volume = sum(float(v) for t, v in saham.bingkai("D")["Volume"].items()
                             if hasil["mulai"] <= t.date().isoformat() <= hasil["akhir"])
                hasil["cakupan"] = round(hasil["total_lembar"] / volume * 100) if volume else None
            return hasil
        except broker.TidakTersedia as e:
            return {"galat": str(e)}

    hasil = cache(("bandar", kode, hari), 600, coba)
    return (gagal(hasil["galat"], 503) if "galat" in hasil else jsonify(hasil))


@bp.get("/api/v1/bandar-besar/<kode>")
def rute_bandar_besar(kode):
    kode = kode.upper()
    bulan = request.args.get("bulan", "3")
    if not KODE.match(kode) or bulan not in ("1", "3", "6", "12"):
        return gagal("Permintaan tidak sah.", 400)
    if not broker.kunci():
        return gagal("Kunci API broker belum diisi. Isi di Setelan.", 503)
    data = riwayat.muat()
    saham = next((s for s in data[1] if s.kode == kode), None) if data else None
    akhir = date.today()

    def coba():
        try:
            hasil = broker.ambil_besar(kode, akhir - timedelta(days=int(bulan) * 30), akhir)
        except broker.TidakTersedia as e:
            return {"galat": str(e)}
        if saham:
            harian = saham.bingkai("D")
            hasil["harga"] = round(float(harian["Close"].iloc[-1]))
            if hasil["mulai"] and hasil["akhir"]:
                volume = sum(float(v) for t, v in harian["Volume"].items()
                             if hasil["mulai"] <= t.date().isoformat() <= hasil["akhir"])
                hasil["cakupan"] = round(hasil["total_lembar"] / volume * 100) if volume else None
        return hasil

    hasil = cache(("bandar-besar", kode, bulan), 3600, coba)
    return (gagal(hasil["galat"], 503) if "galat" in hasil else jsonify(hasil))


@bp.get("/api/v1/sebutan")
def rute_sebutan():
    if not (riwayat.baca() or {}).get("saham"):
        return gagal("Daftar saham sedang disiapkan. Coba lagi satu atau dua menit.", 503)
    return rute_cache("sebutan", 300, sebutan_, "Gagal menghitung saham yang dibicarakan.")


def sebutan_():
    data = riwayat.baca() or {}
    daftar = set(data.get("saham", {}))
    batas = (datetime.now(WIB) - timedelta(hours=24)).isoformat()
    try:
        kabar = [b for b in cache(("berita",), 300, berita) if b["waktu"] >= batas]
    except Exception as e:  # berita gagal tidak boleh menghilangkan hitungan Telegram
        print(f"berita: {e}")
        kabar = []
    pesan, keterangan = sebutan.pesan_telegram()
    publik = kanal_publik.semua_pesan()
    teks = pesan + publik + [(b["sumber"], f"{b['judul']} {b['ringkas']}") for b in kabar]
    tentang = {}
    for b in kabar:
        for kode in sebutan.kode_dalam(f"{b['judul']} {b['ringkas']}", daftar):
            tentang.setdefault(kode, []).append(b)
    saham = [alasan.nilai(s, data["saham"][s["kode"]][1], tentang.get(s["kode"], []))
             for s in sebutan.hitung(teks, daftar, batas=80)]
    # Yang lolos: jenis alasan terbanyak dulu, lalu paling sering disebut.
    lolos = sorted((s for s in saham if s["lolos"]), key=lambda s: (-len(s["alasan"]), -s["jumlah"]))[:20]
    return {"saham": saham[:20], "lolos": lolos, "harga_per": data["tanggal"], "pesan_telegram": len(pesan), "pesan_publik": len(publik),
            "berita": len(kabar), "telegram": keterangan}


EMITEN = Path(__file__).resolve().parent.parent / ".data" / "saham-id" / "data" / "idx" / "stocks.csv"


def jadwal_saham(kode):
    """Tanggal dividen dan laporan keuangan menurut Yahoo."""
    if sumber_tv.aktif():
        return sumber_tv.jadwal(kode)
    k = yf.Ticker(f"{kode}.JK").calendar or {}
    hasil = []
    for kunci, jenis in (("Ex-Dividend Date", "Ex-dividen"), ("Dividend Date", "Pembayaran dividen")):
        if k.get(kunci):
            hasil.append({"kode": kode, "jenis": jenis, "tanggal": k[kunci].isoformat()})
    if k.get("Earnings Date"):
        kira = " (perkiraan)" if k.get("Is Earnings Date Estimate") else ""
        hasil.append({"kode": kode, "jenis": f"Laporan keuangan{kira}", "tanggal": k["Earnings Date"][0].isoformat()})
    return hasil


def baru_tercatat(hari=180):
    try:
        with EMITEN.open(encoding="utf-8-sig", newline="") as f:
            batas = (date.today() - timedelta(days=hari)).isoformat()
            baru = [{"kode": e["code"], "nama": e["name"], "tanggal": e["listing_date"]} for e in csv.DictReader(f)
                    if e["status"] == "active" and e["listing_date"] >= batas]
    except OSError:
        return []
    return sorted(baru, key=lambda x: x["tanggal"], reverse=True)[:20]


@bp.get("/api/v1/kalender")
def rute_kalender():
    kode = [k for k in dict.fromkeys(request.args.get("kode", "").upper().split(",")) if KODE.match(k)][:30]

    def satu(k):
        try:
            return cache(("jadwal", k), 21600, lambda: jadwal_saham(k))
        except Exception as e:  # satu saham gagal tidak membatalkan yang lain
            print(f"jadwal {k}: {type(e).__name__}")
            return []
    with ThreadPoolExecutor(6) as kolam:
        jadwal = [x for daftar in kolam.map(satu, kode) for x in daftar]
    try:
        semua = cache(("berita",), 300, berita)
    except Exception as e:
        print(f"berita: {e}")
        semua = []
    topik, ipo = re.compile(r"RUPS|dividen", re.I), re.compile(r"\bIPO\b")
    pola = re.compile(r"\b(" + "|".join(kode) + r")\b") if kode else None
    kabar = [b for b in semua if ipo.search(b["judul"]) or
             (pola and topik.search(b["judul"]) and pola.search(f"{b['judul']} {b['ringkas']}"))][:12]
    return jsonify({"jadwal": jadwal, "kabar": kabar, "tercatat": baru_tercatat()})

