"""Kripto dan emas: sumber harga harian dan aturan yang dipakai uji balik maupun sinyal hari ini.

Harga harian dari Binance (data-api.binance.vision, tanpa kunci). Emas memakai PAXG (token
berjaminan emas fisik, harganya mengikuti XAUUSD), hari Senin sampai Jumat saja.
"""
import json
import urllib.request

import pandas as pd

KRIPTO = {"BTC": "Bitcoin", "ETH": "Ethereum", "BNB": "BNB", "SOL": "Solana", "XRP": "XRP",
          "DOGE": "Dogecoin", "ADA": "Cardano", "AVAX": "Avalanche", "LINK": "Chainlink", "TRX": "Tron"}
EMAS = {"PAXG": "Emas (XAUUSD)"}


def unduh(koin, sejak="2019-01-01"):
    """Candle harian yang sudah selesai dan candle berjalan, dari tanggal `sejak`."""
    awal, baris = int(pd.Timestamp(sejak).timestamp() * 1000), []
    while True:
        url = f"https://data-api.binance.vision/api/v3/klines?symbol={koin}USDT&interval=1d&limit=1000&startTime={awal}"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ihsg-hub/1.0"}), timeout=30) as r:
            d = json.load(r)
        baris += d
        if len(d) < 1000:
            break
        awal = d[-1][0] + 1
    df = pd.DataFrame([x[1:6] for x in baris], columns=["Open", "High", "Low", "Close", "Volume"], dtype=float,
                      index=pd.to_datetime([x[0] for x in baris], unit="ms"))
    return df[df.index.dayofweek < 5] if koin in EMAS else df


def rsi(c, n):
    d = c.diff()
    naik = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    turun = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + naik / turun)


def _sma(c, n):
    return c.rolling(n).mean()


def _donchian(df, masuk, keluar):
    return (df["Close"] > df["High"].rolling(masuk).max().shift(),
            df["Close"] < df["Low"].rolling(keluar).min().shift())


def _rata(df, n):
    s = _sma(df["Close"], n)
    return df["Close"] > s, df["Close"] < s


def _silang(df, cepat, lambat):
    a, b = _sma(df["Close"], cepat), _sma(df["Close"], lambat)
    return a > b, a < b


def _momentum(df, hari):
    c = df["Close"]
    return c > c.shift(hari), c <= c.shift(hari)


def _rsi2(df):
    c = df["Close"]
    return (rsi(c, 2) < 10) & (c > _sma(c, 200)), c > _sma(c, 5)


def _ibs(df):
    ibs = (df["Close"] - df["Low"]) / (df["High"] - df["Low"])
    return ibs < 0.15, df["Close"] > df["High"].shift()


def _bollinger(df):
    c = df["Close"]
    tengah = _sma(c, 20)
    return c < tengah - 2 * c.rolling(20).std(), c > tengah


# kunci: (nama, aturan dalam kalimat, fungsi -> (masuk, keluar))
ATURAN = {
    "donchian20": ("Tembus 20 hari", "Beli bila tutup di atas tertinggi 20 hari sebelumnya; jual bila tutup di bawah terendah 10 hari.", lambda d: _donchian(d, 20, 10)),
    "donchian55": ("Tembus 55 hari", "Beli bila tutup di atas tertinggi 55 hari; jual bila tutup di bawah terendah 20 hari.", lambda d: _donchian(d, 55, 20)),
    "sma50": ("Di atas rata-rata 50 hari", "Pegang selama harga tutup di atas SMA 50.", lambda d: _rata(d, 50)),
    "sma200": ("Di atas rata-rata 200 hari", "Pegang selama harga tutup di atas SMA 200.", lambda d: _rata(d, 200)),
    "silang": ("SMA 20 di atas SMA 50", "Pegang selama SMA 20 di atas SMA 50.", lambda d: _silang(d, 20, 50)),
    "momentum7": ("Momentum 1 minggu", "Pegang bila harga lebih tinggi daripada 7 candle lalu.", lambda d: _momentum(d, 7)),
    "momentum30": ("Momentum 30 candle", "Pegang bila harga lebih tinggi daripada 30 candle lalu.", lambda d: _momentum(d, 30)),
    "rsi2": ("RSI 2 di bawah 10", "Beli saat RSI 2 di bawah 10 dan harga di atas SMA 200; jual saat tutup di atas SMA 5.", _rsi2),
    "ibs": ("Tutup dekat terendah", "Beli bila tutup di 15% terbawah rentang hari itu; jual bila tutup di atas tertinggi kemarin.", _ibs),
    "bollinger": ("Pantul Bollinger", "Beli bila tutup di bawah pita bawah Bollinger 20; jual saat kembali ke rata-rata 20.", _bollinger),
}


def balik(df):
    """Cermin harga, supaya aturan beli yang sama menjadi aturan jual (short)."""
    return pd.DataFrame({"Open": -df["Open"], "High": -df["Low"], "Low": -df["High"], "Close": -df["Close"]}, index=df.index)


def posisi(masuk, keluar):
    """Deret True selama posisi terbuka menurut penutupan hari itu."""
    buka, hasil = False, []
    for m, k in zip(masuk.to_numpy(), keluar.to_numpy()):
        buka = (not k) if buka else bool(m and not k)
        hasil.append(buka)
    return pd.Series(hasil, index=masuk.index)


def keadaan(koin):
    """Harga terakhir dan status tiap aturan menurut candle harian yang sudah selesai (UTC)."""
    mulai = pd.Timestamp.utcnow().tz_localize(None).normalize() - pd.Timedelta(days=450)
    semua = unduh(koin, mulai.strftime("%Y-%m-%d"))
    selesai = semua[semua.index < pd.Timestamp.utcnow().tz_localize(None).normalize()]
    aturan = {}
    for k, (_, _, fungsi) in ATURAN.items():
        p = posisi(*fungsi(selesai))
        aturan[k] = {"pegang": bool(p.iat[-1]), "baru": bool(p.iat[-1] != p.iat[-2])}
    harga, lalu = float(semua["Close"].iat[-1]), float(selesai["Close"].iat[-1])
    if harga == lalu and semua.index[-1] == selesai.index[-1]:  # akhir pekan: bandingkan dengan hari sebelumnya
        lalu = float(selesai["Close"].iat[-2])
    return {"harga": harga, "persen": (harga / lalu - 1) * 100, "tanggal": selesai.index[-1].strftime("%Y-%m-%d"), "aturan": aturan}


def harga_emas():
    """XAUUSD spot dari pemindai TradingView (tidak resmi)."""
    isi = {"symbols": {"tickers": ["OANDA:XAUUSD"]}, "columns": ["close", "change"]}
    permintaan = urllib.request.Request("https://scanner.tradingview.com/global/scan", json.dumps(isi).encode(),
                                        {"Content-Type": "application/json", "User-Agent": "ihsg-hub/1.0"})
    with urllib.request.urlopen(permintaan, timeout=20) as r:
        harga, persen = json.load(r)["data"][0]["d"]
    return {"harga": harga, "persen": persen}
