"""Ringkasan satu saham dari data harian yfinance: dipakai screener dan pantauan."""
import logging

import pandas as pd
import yfinance as yf

from core_engine.indicators import append_indicators
from core_engine.rumus import Saham
from core_engine.strategy import analyze_strategy

# Saham yang sudah delisting selalu gagal; tidak perlu membanjiri log tiap sinkron.
logging.getLogger("yfinance").setLevel(logging.CRITICAL)


def unduh_harian(kode, period="6mo"):
    """{kode: DataFrame harian} untuk daftar kode BEI (tanpa akhiran .JK)."""
    simbol = [f"{k}.JK" for k in kode]
    data = yf.download(simbol, period=period, interval="1d", group_by="ticker",
                       auto_adjust=False, progress=False, threads=True)
    bingkai = tambal(data, simbol)
    hasil = {}
    for k, s in zip(kode, simbol):
        df = bingkai.get(s)
        if df is None:
            continue
        df = df.dropna(subset=["Close"])
        df = df[df["Volume"] > 0]
        if len(df) >= 2:
            hasil[k] = df
    return hasil


def tambal(data, simbol):
    """{simbol: DataFrame} dari unduhan banyak simbol, dengan harga tutup yang kosong diisi.

    Setelah tengah malam Yahoo kadang mengosongkan harga tutup hari terakhir (saham dan
    indeks Asia); harganya masih ada di data per jam.
    """
    if data.empty:
        return {}
    bingkai = {s: data[s].dropna(how="all").copy() for s in simbol if s in data.columns.get_level_values(0)}
    bingkai = {s: df for s, df in bingkai.items() if len(df)}
    kosong = [s for s, df in bingkai.items() if pd.isna(df["Close"].iloc[-1]) and
              (pd.notna(df["High"].iloc[-1]) or df["Volume"].iloc[-1] > 0)]
    for s, (tanggal, harga) in tutup_dari_jam(kosong).items():
        if tanggal == bingkai[s].index[-1].date():
            bingkai[s].loc[bingkai[s].index[-1], "Close"] = harga
    return bingkai


def tutup_dari_jam(simbol):
    """{simbol: (tanggal, harga terakhir)} dari data per jam."""
    if not simbol:
        return {}
    data = yf.download(simbol, period="5d", interval="1h", group_by="ticker",
                       auto_adjust=False, progress=False, threads=True)
    hasil = {}
    for s in simbol:
        if not data.empty and s in data.columns.get_level_values(0):
            tutup = data[s]["Close"].dropna()
            if len(tutup):
                hasil[s] = (tutup.index[-1].date(), float(tutup.iloc[-1]))
    return hasil


def bulat(x, n=2):
    return None if pd.isna(x) else round(float(x), n)


def stochastic(df):
    """Stochastic slow (10, 5, 5) harian dan mingguan, sama dengan stoch_k/stoch_d di rumus.

    arah: 1 naik, -1 turun, 0 tetap, dibanding candle sebelumnya. Candle mingguan bisa masih berjalan.
    """
    saham = Saham("", "", df)
    hasil = {}
    for kunci, waktu in (("harian", "D"), ("mingguan", "W")):
        isi = {}
        for nama, angka in (("k", (10, 5)), ("d", (10, 5, 5))):
            deret = saham.deret(waktu, f"stoch_{nama}", None, angka)
            kini, lalu = (deret.iat[-1], deret.iat[-2]) if len(deret) >= 2 else (None, None)
            if pd.isna(kini) or pd.isna(lalu):
                isi = None
                break
            beda = round(float(kini), 1) - round(float(lalu), 1)
            isi.update({nama: round(float(kini), 1), f"arah_{nama}": (beda > 0) - (beda < 0)})
        hasil[kunci] = isi
    return hasil


def pola_candle(df):
    """Pola pada candle terakhir: hammer, engulfing naik atau turun, doji."""
    if len(df) < 6:
        return []
    a, b = df.iloc[-1], df.iloc[-2]
    rentang = a["High"] - a["Low"]
    if not rentang > 0:
        return []
    badan = abs(a["Close"] - a["Open"])
    ekor_bawah = min(a["Open"], a["Close"]) - a["Low"]
    ekor_atas = a["High"] - max(a["Open"], a["Close"])
    hasil = []
    # Hammer hanya berarti setelah turun.
    if badan > rentang * 0.1 and ekor_bawah >= 2 * badan and ekor_atas <= rentang * 0.1 and b["Close"] < df["Close"].iloc[-6]:
        hasil.append("hammer")
    if badan <= rentang * 0.1:
        hasil.append("doji")
    if (b["Close"] < b["Open"] and a["Close"] > a["Open"] and a["Open"] <= b["Close"] and a["Close"] >= b["Open"]
            and badan > abs(b["Close"] - b["Open"])):
        hasil.append("engulfing-naik")
    if (b["Close"] > b["Open"] and a["Close"] < a["Open"] and a["Open"] >= b["Close"] and a["Close"] <= b["Open"]
            and badan > abs(b["Close"] - b["Open"])):
        hasil.append("engulfing-turun")
    return hasil


def ringkas(df):
    akhir, sebelum = df.iloc[-1], df.iloc[-2]
    hasil = {
        "tanggal": df.index[-1].strftime("%Y-%m-%d"),
        "harga": bulat(akhir["Close"]),
        "persen": bulat((akhir["Close"] / sebelum["Close"] - 1) * 100),
        "volume": int(akhir["Volume"]),
        "nilai": int(akhir["Volume"] * akhir["Close"]),
        "rsi": None, "sma20": None, "sma50": None,
        "bsjp": None, "daytrade": None, "swing": None,
        "stoch": stochastic(df), "pola": pola_candle(df),
    }
    if len(df) < 50:
        return hasil  # skor butuh SMA 50
    lengkap = append_indicators(df, df.tail(1))
    baris = lengkap.iloc[-1]
    skor = analyze_strategy(lengkap)
    hasil.update(rsi=bulat(baris["RSI_14"]), sma20=bulat(baris["SMA_20"]), sma50=bulat(baris["SMA_50"]),
                 **{k: v["score"] for k, v in skor.items()})
    return hasil
