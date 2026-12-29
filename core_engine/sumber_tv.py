"""Sumber data tanpa Yahoo, untuk server yang IP-nya ditolak Yahoo (SUMBER_HARGA=tradingview).

Harga hari ini, valuasi, indeks dunia: pemindai TradingView (tidak resmi, tertunda 10 menit).
Riwayat yang bolong, IHSG, laporan keuangan, dividen: salinan github.com/risan/saham-id.
Riwayat 3 tahun tidak bisa diambil dari sini: harus sudah ada di .data/harian.pkl (disalin dari laptop).
"""
import csv
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

AKAR = Path(__file__).resolve().parent.parent
IDX = AKAR / ".data" / "saham-id" / "data"
WIB = timezone(timedelta(hours=7))
KOLOM = ["Open", "High", "Low", "Close", "Volume"]


def aktif():
    return os.environ.get("SUMBER_HARGA") == "tradingview"


def pindai(pasar, kolom, simbol=None):
    """{simbol: {kolom: nilai}}. Tanpa simbol: semua saham di pasar itu."""
    isi = {"columns": kolom}
    if simbol:
        isi["symbols"] = {"tickers": list(simbol)}
    else:
        isi.update(range=[0, 2000], filter=[{"left": "type", "operation": "equal", "right": "stock"}])
    permintaan = urllib.request.Request(f"https://scanner.tradingview.com/{pasar}/scan", json.dumps(isi).encode(),
                                        {"Content-Type": "application/json", "User-Agent": "ihsg-hub/1.0"})
    with urllib.request.urlopen(permintaan, timeout=30) as r:
        data = json.load(r)["data"]
    return {x["s"]: dict(zip(kolom, x["d"])) for x in data}


def tanggal(detik):
    return pd.Timestamp(datetime.fromtimestamp(detik, WIB).date())


def candle_hari_ini():
    """{kode: (tanggal, [O, H, L, C, V])} candle harian terakhir semua saham."""
    hasil = {}
    for simbol, d in pindai("indonesia", ["open", "high", "low", "close", "volume", "time"]).items():
        if d["close"] and d["volume"] and d["time"]:
            isi = [d["open"] or d["close"], d["high"] or d["close"], d["low"] or d["close"], d["close"], d["volume"]]
            hasil[simbol.split(":")[1]] = (tanggal(d["time"]), isi)
    return hasil


def baca_csv(berkas):
    try:
        with berkas.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


def tambal_riwayat(df, kode):
    """Isi hari yang belum ada (server sempat mati) dari data harian saham-id."""
    batas = (df.index[-1] - pd.Timedelta(days=7)).strftime("%Y-%m-%d")
    baris = {}
    for b in baca_csv(IDX / "idx" / "prices" / f"{kode}.csv"):
        if b["date"] >= batas and float(b["volume"] or 0) > 0:
            tutup = float(b["close"])
            baris[pd.Timestamp(b["date"])] = [float(b["open"] or 0) or tutup, float(b["high"] or 0) or tutup,
                                             float(b["low"] or 0) or tutup, tutup, float(b["volume"])]
    return sisipkan(df, baris)


def sisipkan(df, baris):
    """Tambah atau ganti candle {tanggal: [O, H, L, C, V]}."""
    if not baris:
        return df
    baru = pd.DataFrame.from_dict(baris, orient="index", columns=KOLOM)
    gabungan = pd.concat([df[~df.index.isin(baru.index)], baru]).sort_index()
    return gabungan.astype({"Volume": "int64"})


def ihsg(riwayat_saham):
    """(harian, hari_ini) IHSG untuk analisis. Riwayat hanya harga tutup; volume = jumlah volume semua saham."""
    tutup = {pd.Timestamp(b["date"]): float(b["value"]) for b in baca_csv(IDX / "indices" / "ihsg.csv")[-90:]}
    harian = pd.DataFrame({k: pd.Series(tutup) for k in ("Open", "High", "Low", "Close")}).sort_index()
    d = pindai("indonesia", ["open", "high", "low", "close", "time"], ["IDX:COMPOSITE"])["IDX:COMPOSITE"]
    hari = tanggal(d["time"])
    harian.loc[hari] = [d["open"], d["high"], d["low"], d["close"]]
    harian = harian.sort_index()
    volume = pd.concat([df["Volume"].tail(120) for _, df in riwayat_saham.values()]).groupby(level=0).sum()
    harian["Volume"] = volume.reindex(harian.index).ffill().fillna(0)
    sekarang = datetime.now(WIB).replace(tzinfo=None)
    waktu = sekarang if sekarang.date() == hari.date() else hari.replace(hour=16)
    return harian, pd.DataFrame([harian.loc[hari]], index=pd.DatetimeIndex([waktu]))


def detail(kode):
    """Bentuk yang sama dengan api.saham.detail."""
    kolom = ["description", "market_cap_basic", "price_earnings_ttm", "price_book_fq", "return_on_equity",
             "dividends_yield_current", "sector", "industry"]
    d = pindai("indonesia", kolom, [f"IDX:{kode}"]).get(f"IDX:{kode}")
    if not d:
        raise LookupError(kode)
    tahunan = [b for b in baca_csv(IDX / "financials" / f"{kode}.csv") if b["period"] == "FY"][::-1][:4]

    def angka(x):
        return float(x) if x else None
    return {
        "kode": kode, "nama": d["description"], "sektor": d["sector"], "industri": d["industry"], "profil": None, "situs": None,
        "mata_uang": tahunan[0]["currency"] if tahunan else "IDR", "kapitalisasi": d["market_cap_basic"],
        "per": d["price_earnings_ttm"], "pbv": d["price_book_fq"],
        "roe": None if d["return_on_equity"] is None else d["return_on_equity"] / 100,  # halaman mengalikan 100
        "yield": d["dividends_yield_current"],
        "laba_rugi": [{"tahun": int(b["period_end"][:4]), "pendapatan": angka(b["revenue"]), "laba": angka(b["net_profit"])} for b in tahunan],
        "neraca": [{"tahun": int(b["period_end"][:4]), "aset": angka(b.get("total_assets")), "ekuitas": angka(b.get("total_equity")),
                    "utang": angka(b.get("total_liabilities"))} for b in tahunan],
        "dividen": [{"tanggal": b["date"], "per_saham": float(b.get("amount") or b.get("dividend") or 0)}
                    for b in baca_csv(IDX / "corporate-actions" / "dividends" / f"{kode}.csv")[-6:]][::-1],
    }


INDEKS = {"^GSPC": "SP:SPX", "^DJI": "DJ:DJI", "^IXIC": "NASDAQ:IXIC", "^N225": "TVC:NI225", "^HSI": "TVC:HSI",
          "^STI": "TVC:STI", "^KS11": "TVC:KOSPI", "^FTSE": "TVC:UKX", "^GDAXI": "XETR:DAX"}
SIMPANAN = AKAR / ".data" / "global.json"


def indeks_dunia(daftar):
    """daftar: [(simbol Yahoo, nama, wilayah)]. Grafik kecil dibangun dari harga yang pernah dilihat."""
    data = pindai("global", ["close", "change", "time"], INDEKS.values())
    try:
        simpanan = json.loads(SIMPANAN.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        simpanan = {}
    hasil = []
    for simbol, nama, wilayah in daftar:
        d = data.get(INDEKS.get(simbol))
        if not d or not d["close"]:
            continue
        hari = tanggal(d["time"])
        deret = simpanan.setdefault(simbol, {})
        if not deret:  # belum ada riwayat: mulai dari penutupan sebelumnya
            deret[(hari - pd.Timedelta(days=1)).strftime("%Y-%m-%d")] = d["close"] / (1 + d["change"] / 100)
        deret[hari.strftime("%Y-%m-%d")] = d["close"]
        simpanan[simbol] = deret = dict(sorted(deret.items())[-24:])
        hasil.append({"nama": nama, "wilayah": wilayah, "nilai": float(d["close"]), "persen": float(d["change"]),
                      "tanggal": hari.strftime("%Y-%m-%d"), "deret": [round(float(x), 2) for x in deret.values()]})
    if not hasil:
        raise RuntimeError("kosong")
    SIMPANAN.write_text(json.dumps(simpanan), encoding="utf-8")
    return hasil


def jadwal(kode):
    d = pindai("indonesia", ["dividend_ex_date_upcoming", "earnings_release_next_date"], [f"IDX:{kode}"]).get(f"IDX:{kode}", {})
    return [{"kode": kode, "jenis": jenis, "tanggal": tanggal(d[k]).strftime("%Y-%m-%d")}
            for k, jenis in (("dividend_ex_date_upcoming", "Ex-dividen"), ("earnings_release_next_date", "Laporan keuangan")) if d.get(k)]
