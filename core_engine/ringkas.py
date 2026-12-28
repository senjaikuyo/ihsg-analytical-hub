"""Ringkasan satu saham dari data harian yfinance: dipakai screener dan pantauan."""
import logging

import pandas as pd
import yfinance as yf

from core_engine.indicators import append_indicators
from core_engine.strategy import analyze_strategy

# Saham yang sudah delisting selalu gagal; tidak perlu membanjiri log tiap sinkron.
logging.getLogger("yfinance").setLevel(logging.CRITICAL)


def unduh_harian(kode, period="6mo"):
    """{kode: DataFrame harian} untuk daftar kode BEI (tanpa akhiran .JK)."""
    simbol = [f"{k}.JK" for k in kode]
    data = yf.download(simbol, period=period, interval="1d", group_by="ticker",
                       auto_adjust=False, progress=False, threads=True)
    ada = [] if data.empty else [s for s in simbol if s in data.columns.get_level_values(0)]
    tambal = tutup_dari_jam([s for s in ada if kosong_di_akhir(data[s])])
    hasil = {}
    for k, s in zip(kode, simbol):
        if s not in ada:
            continue
        df = data[s].copy()
        if s in tambal and tambal[s][0] == df.index[-1].date():
            df.loc[df.index[-1], "Close"] = tambal[s][1]
        df = df.dropna(subset=["Close"])
        df = df[df["Volume"] > 0]
        if len(df) >= 2:
            hasil[k] = df
    return hasil


def kosong_di_akhir(df):
    """Setelah tengah malam Yahoo kadang mengosongkan harga tutup hari terakhir."""
    akhir = df.iloc[-1]
    return pd.isna(akhir["Close"]) and akhir["Volume"] > 0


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
    }
    if len(df) < 50:
        return hasil  # skor butuh SMA 50
    lengkap = append_indicators(df, df.tail(1))
    baris = lengkap.iloc[-1]
    skor = analyze_strategy(lengkap)
    hasil.update(rsi=bulat(baris["RSI_14"]), sma20=bulat(baris["SMA_20"]), sma50=bulat(baris["SMA_50"]),
                 **{k: v["score"] for k, v in skor.items()})
    return hasil
