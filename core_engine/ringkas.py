"""Ringkasan satu saham dari data harian yfinance: dipakai screener dan pantauan."""
import pandas as pd
import yfinance as yf

from core_engine.indicators import append_indicators
from core_engine.strategy import analyze_strategy


def unduh_harian(kode, period="6mo"):
    """{kode: DataFrame harian} untuk daftar kode BEI (tanpa akhiran .JK)."""
    simbol = [f"{k}.JK" for k in kode]
    data = yf.download(simbol, period=period, interval="1d", group_by="ticker",
                       auto_adjust=False, progress=False, threads=True)
    hasil = {}
    for k, s in zip(kode, simbol):
        if data.empty or s not in data.columns.get_level_values(0):
            continue
        df = data[s].dropna(subset=["Close"])
        df = df[df["Volume"] > 0]
        if len(df) >= 2:
            hasil[k] = df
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
