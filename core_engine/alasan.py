"""Alasan di balik saham yang ramai dibahas: tanda teknikal, berita, dan nada pesan.

Saham baru dianggap punya alasan bila harganya naik dan ada pendukungnya.
Ini aturan praktis berbasis kata kunci dan harga harian, bukan saran beli.
"""
import re

from core_engine.ringkas import pola_candle, stochastic

POSITIF = re.compile(
    r"laba\b[^.]{0,40}\b(naik|tumbuh|melonjak|meroket)|dividen|buyback|akuisisi|kontrak baru|raih kontrak|ekspansi|"
    r"akumulasi|net buy|asing (borong|beli|koleksi)|breakout|menguat|melesat|melonjak|terbang|\bARA\b|"
    r"(spec(ulative)? |strong )buy|rekomendasi beli|target price|upgrade", re.I)
NEGATIF = re.compile(
    r"anjlok|ambles|melemah|merosot|longsor|\bARB\b|suspensi|suspend|\bUMA\b|unusual market|gagal bayar|PKPU|pailit|delisting|"
    r"\brugi\b|net sell|asing (jual|lepas|buang)|distribusi saham|top loser|cut ?loss|downgrade", re.I)
WASPADA = re.compile(r"suspensi|suspend|\bUMA\b|unusual market|gagal bayar|PKPU|pailit|delisting", re.I)


def nada(teks):
    """1 positif, -1 negatif, 0 netral atau campur."""
    selisih = len(POSITIF.findall(teks)) - len(NEGATIF.findall(teks))
    return (selisih > 0) - (selisih < 0)


def teknikal(df):
    """(persen hari terakhir, [tanda teknikal yang mendukung kenaikan])."""
    if len(df) < 21:
        return None, []
    akhir, sebelum, lalu = df.iloc[-1], df.iloc[-2], df.iloc[-21:-1]
    tanda = []
    volume = lalu["Volume"].mean()
    if volume and akhir["Volume"] >= 1.5 * volume:
        tanda.append(f"volume {akhir['Volume'] / volume:.1f}x rata-rata".replace(".", ","))
    if akhir["Close"] > lalu["High"].max():
        tanda.append("tembus harga tertinggi 20 hari")
    if akhir["Close"] > df["Close"].tail(20).mean():
        tanda.append("di atas SMA 20")
    harian = stochastic(df).get("harian") or {}
    if harian.get("arah_k") == "naik" and harian.get("k", 0) > harian.get("d", 100):
        tanda.append("stochastic harian naik")
    tanda += [f"candle {p.replace('_', ' ')}" for p in pola_candle(df) if p in ("hammer", "engulfing_naik")]
    return float((akhir["Close"] / sebelum["Close"] - 1) * 100), tanda


def nilai(saham, df, berita):
    """Tambahkan persen, alasan, dan lolos ke satu hasil sebutan. berita: [{judul, tautan, sumber}] tentang saham itu."""
    persen, tanda = teknikal(df)
    kabar = [b for b in berita if nada(b["judul"]) >= 0]
    positif, negatif = saham["positif"], saham["negatif"]
    alasan = []
    if len(tanda) >= 2:
        alasan.append({"jenis": "Teknikal", "isi": ", ".join(tanda)})
    if kabar:
        alasan.append({"jenis": "Berita", "isi": kabar[0]["judul"], "tautan": kabar[0]["tautan"]})
    if positif >= 2 and positif > negatif:
        alasan.append({"jenis": "Sentimen", "isi": f"{positif} pesan bernada positif, {negatif} negatif"})
    saham.update(persen=None if persen is None else round(persen, 2), alasan=alasan,
                 lolos=bool(alasan) and persen is not None and persen > 0 and negatif <= positif and not saham["waspada"])
    return saham
