"""Strategi dan pola candle yang diuji balik di scripts/uji_strategi.py.

Semua dihitung sekaligus untuk seluruh riwayat (dipakai uji balik), dan baris terakhirnya
dipakai halaman untuk melihat sinyal hari ini. Strategi diambil dari riset publik
(Connors RSI 2, IBS, 52 minggu tertinggi George & Hwang, Donchian, NR7, golden cross)
lalu diuji ulang di BEI; hasil di luar negeri tidak berlaku otomatis di sini.
"""
import numpy as np
import pandas as pd

M = 1e9


def _rsi_wilder(c, n):
    d = c.diff()
    naik = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    turun = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + naik / turun)


def _keluar_di_atas_sma5(s, k):
    return s["Close"].iat[k] > s["sma5"].iat[k]


def _keluar_di_bawah_sma20(s, k):
    return s["Close"].iat[k] < s["sma20"].iat[k]


def _keluar_di_bawah_low10(s, k):
    return s["Close"].iat[k] < s["low10"].iat[k]


def _keluar_death_cross(s, k):
    return s["sma20"].iat[k] < s["sma50"].iat[k]


# masuk: 'tutup' = beli di harga penutupan (sesi pre-closing), 'buka' = pembukaan besok.
STRATEGI = {
    "asing20": {"nama": "Asing akumulasi 20 hari", "aturan": "Net beli asing 20 hari minimal 5% dari nilai transaksi dan hari ini asing beli bersih; beli pembukaan besok, jual penutupan hari ke-20",
                "masuk": "buka", "keluar": "tutup", "tahan": 20, "sumber": "data asing BEI; versi 20 hari dari Asing akumulasi"},
    "rsi2_asing": {"nama": "RSI 2 + asing beli", "aturan": "RSI(2) di bawah 10, harga di atas rata-rata 200 hari, dan net asing 5 hari positif; beli di penutupan, jual saat tutup di atas rata-rata 5 hari, paling lama 10 hari",
                   "masuk": "tutup", "keluar": _keluar_di_atas_sma5, "tahan": 10, "sumber": "Larry Connors, ditambah saringan asing"},
    "rsi2": {"nama": "RSI 2 jenuh jual", "aturan": "RSI(2) di bawah 10 dan harga di atas rata-rata 200 hari; beli di penutupan, jual saat tutup di atas rata-rata 5 hari, paling lama 10 hari",
             "masuk": "tutup", "keluar": _keluar_di_atas_sma5, "tahan": 10, "sumber": "Larry Connors"},
    "ibs": {"nama": "IBS rendah", "aturan": "Tutup di 20% bawah rentang hari ini dan di atas rata-rata 200 hari; beli di penutupan, jual penutupan besok",
            "masuk": "tutup", "keluar": "tutup", "tahan": 1, "sumber": "Internal Bar Strength"},
    "tinggi52": {"nama": "Tembus tertinggi 52 minggu", "aturan": "Tutup di atas harga tertinggi setahun dengan volume 1,5x rata-rata; beli pembukaan besok, jual saat tutup di bawah rata-rata 20 hari, paling lama 40 hari",
                 "masuk": "buka", "keluar": _keluar_di_bawah_sma20, "tahan": 40, "sumber": "George & Hwang"},
    "donchian": {"nama": "Tembus tertinggi 20 hari", "aturan": "Tutup di atas harga tertinggi 20 hari dengan volume 1,5x rata-rata; beli pembukaan besok, jual saat tutup di bawah terendah 10 hari, paling lama 20 hari",
                 "masuk": "buka", "keluar": _keluar_di_bawah_low10, "tahan": 20, "sumber": "Donchian, Turtle"},
    "nr7": {"nama": "NR7 dalam tren naik", "aturan": "Rentang hari ini tersempit dari 7 hari, harga di atas rata-rata 50 hari; beli pembukaan besok, jual penutupan hari ke-5",
            "masuk": "buka", "keluar": "tutup", "tahan": 5, "sumber": "Toby Crabel"},
    "golden": {"nama": "Golden cross 20/50", "aturan": "Rata-rata 20 hari memotong ke atas rata-rata 50 hari; beli pembukaan besok, jual saat memotong turun, paling lama 60 hari",
               "masuk": "buka", "keluar": _keluar_death_cross, "tahan": 60, "sumber": "umum"},
    "asing": {"nama": "Asing akumulasi", "aturan": "Net beli asing 5 hari minimal 10% dari nilai transaksi dan hari ini asing beli bersih; beli pembukaan besok, jual penutupan hari ke-20",
              "masuk": "buka", "keluar": "tutup", "tahan": 20, "sumber": "data asing BEI (risan/saham-id)"},
    "pantul": {"nama": "Pantulan setelah anjlok", "aturan": "Turun 7% atau lebih hari ini; beli di penutupan, jual pembukaan besok",
               "masuk": "tutup", "keluar": "buka1", "tahan": 1, "sumber": "riset pembalikan semalam di BEI"},
    "bsjp": {"nama": "BSJP skor Kuat", "aturan": "Skor BSJP 70 ke atas; beli di penutupan, jual pembukaan besok",
             "masuk": "tutup", "keluar": "buka1", "tahan": 1, "sumber": "skor app ini"},
    "daytrade": {"nama": "Daytrade skor Kuat", "aturan": "Skor Daytrade 70 ke atas; beli pembukaan besok, jual penutupan besok",
                 "masuk": "buka", "keluar": "tutup", "tahan": 1, "sumber": "skor app ini", "kartu": True},
    "swing": {"nama": "Swing skor Kuat", "aturan": "Skor Swing 70 ke atas; beli pembukaan besok, jual penutupan hari ke-5",
              "masuk": "buka", "keluar": "tutup", "tahan": 5, "sumber": "skor app ini", "kartu": True},
}

# arah: 1 tanda naik, -1 tanda turun, 0 netral
POLA = {
    "hammer": {"nama": "Hammer", "arah": 1},
    "inverted_hammer": {"nama": "Inverted hammer", "arah": 1},
    "dragonfly": {"nama": "Dragonfly doji", "arah": 1},
    "engulfing_naik": {"nama": "Engulfing naik", "arah": 1},
    "piercing": {"nama": "Piercing line", "arah": 1},
    "harami_naik": {"nama": "Harami naik", "arah": 1},
    "morning_star": {"nama": "Morning star", "arah": 1},
    "tiga_prajurit": {"nama": "Three white soldiers", "arah": 1},
    "tiga_garis": {"nama": "Three line strike", "arah": 1},
    "tweezer_bawah": {"nama": "Tweezer bottom", "arah": 1},
    "marubozu_naik": {"nama": "Marubozu hijau", "arah": 1},
    "doji": {"nama": "Doji", "arah": 0},
    "hanging_man": {"nama": "Hanging man", "arah": -1},
    "shooting_star": {"nama": "Shooting star", "arah": -1},
    "engulfing_turun": {"nama": "Engulfing turun", "arah": -1},
    "dark_cloud": {"nama": "Dark cloud cover", "arah": -1},
    "harami_turun": {"nama": "Harami turun", "arah": -1},
    "evening_star": {"nama": "Evening star", "arah": -1},
    "tiga_gagak": {"nama": "Three black crows", "arah": -1},
}


def _geser(x, n):
    y = np.full_like(x, np.nan)
    if n < len(x):
        y[n:] = x[:-n]
    return y


def pola(df):
    """Semua pola untuk tiap candle (array numpy bool). Memakai numpy supaya cepat."""
    o, h, l, c = (df[k].to_numpy(dtype=float) for k in ("Open", "High", "Low", "Close"))
    with np.errstate(invalid="ignore"):
        rng = h - l
        badan = np.abs(c - o)
        atas = h - np.maximum(o, c)
        bawah = np.minimum(o, c) - l
        hijau, merah = c > o, c < o
        ada = rng > 0
        g = lambda x, n=1: _geser(x, n)
        turun_dulu, naik_dulu = g(c) < g(c, 6), g(c) > g(c, 6)
        b1, o1, c1, l1 = g(badan), g(o), g(c), g(l)
        b2, o2, c2 = g(badan, 2), g(o, 2), g(c, 2)
        rata_badan = g(pd.Series(badan).rolling(10).mean().to_numpy())
        panjang1 = b1 > rata_badan
        palu = ada & (badan > 0.1 * rng) & (bawah >= 2 * badan) & (atas <= 0.1 * rng)
        palu_terbalik = ada & (badan > 0.1 * rng) & (atas >= 2 * badan) & (bawah <= 0.1 * rng)
        doji = ada & (badan <= 0.1 * rng)
        tengah1, tengah2 = (o1 + c1) / 2, (o2 + c2) / 2
        hasil = {
            "hammer": palu & turun_dulu,
            "hanging_man": palu & naik_dulu,
            "inverted_hammer": palu_terbalik & turun_dulu,
            "shooting_star": palu_terbalik & naik_dulu,
            "doji": doji,
            "dragonfly": doji & (bawah >= 0.7 * rng) & turun_dulu,
            "engulfing_naik": (c1 < o1) & hijau & (o <= c1) & (c >= o1) & (badan > b1),
            "engulfing_turun": (c1 > o1) & merah & (o >= c1) & (c <= o1) & (badan > b1),
            "piercing": (c1 < o1) & panjang1 & hijau & (o < c1) & (c > tengah1) & (c < o1) & turun_dulu,
            "dark_cloud": (c1 > o1) & panjang1 & merah & (o > c1) & (c < tengah1) & (c > o1) & naik_dulu,
            "harami_naik": (c1 < o1) & panjang1 & hijau & (o > c1) & (c < o1) & (badan < b1) & turun_dulu,
            "harami_turun": (c1 > o1) & panjang1 & merah & (o < c1) & (c > o1) & (badan < b1) & naik_dulu,
            "morning_star": (c2 < o2) & (b2 > rata_badan) & (b1 <= 0.3 * b2) & (np.maximum(o1, c1) <= c2)
                            & hijau & (c > tengah2) & (g(c, 2) < g(c, 7)),
            "evening_star": (c2 > o2) & (b2 > rata_badan) & (b1 <= 0.3 * b2) & (np.minimum(o1, c1) >= c2)
                            & merah & (c < tengah2) & (g(c, 2) > g(c, 7)),
            "tiga_prajurit": hijau & (c1 > o1) & (c2 > o2) & (c > c1) & (c1 > c2) & (o > o1) & (o <= c1) & (o1 > o2) & (o1 <= c2)
                             & (atas <= 0.25 * rng) & (badan > 0.5 * rng),
            "tiga_gagak": merah & (c1 < o1) & (c2 < o2) & (c < c1) & (c1 < c2) & (o < o1) & (o >= c1) & (o1 < o2) & (o1 >= c2)
                          & (bawah <= 0.25 * rng) & (badan > 0.5 * rng),
            "tiga_garis": (g(c, 3) < g(o, 3)) & (c2 < o2) & (c1 < o1) & (c2 < g(c, 3)) & (c1 < c2) & hijau & (o <= c1) & (c >= g(o, 3)),
            "tweezer_bawah": (c1 < o1) & hijau & (np.abs(l - l1) <= 0.002 * c) & turun_dulu,
            "marubozu_naik": hijau & ada & (badan >= 0.95 * rng) & (rng >= 0.03 * c),
        }
    return {k: pd.Series(v, index=df.index) for k, v in hasil.items()}


def baca_asing(kode):
    """Net asing harian (rupiah perkiraan) dan nilai transaksi, dari salinan risan/saham-id. None bila tidak ada."""
    from pathlib import Path
    berkas = Path(__file__).resolve().parent.parent / ".data" / "saham-id" / "data" / "idx" / "prices" / f"{kode}.csv"
    if not berkas.exists():
        return None
    d = pd.read_csv(berkas, usecols=["date", "close", "volume", "value", "foreign_buy", "foreign_sell"], parse_dates=["date"])
    harga = (d["value"] / d["volume"]).where(d["volume"] > 0, d["close"])
    return pd.DataFrame({"net": (d["foreign_buy"] - d["foreign_sell"]) * harga, "nilai": d["value"]}).set_index(d["date"])


def hitung(df, asing=None, dengan_pola=True, dengan_skor=True, asing_terakhir=False):
    """DataFrame indikator, sinyal strategi (nama STRATEGI), dan pola (pola_<nama>). asing: hasil baca_asing."""
    o, h, l, c, v = df["Open"], df["High"], df["Low"], df["Close"], df["Volume"].fillna(0)
    s = pd.DataFrame({"Open": o, "Close": c}, index=df.index)
    for n in (5, 20, 50, 200):
        s[f"sma{n}"] = c.rolling(n).mean()
    rv = v / v.shift().rolling(20).mean()
    rng = h - l
    s["nilai_rata"] = (v * c).rolling(20).mean()
    s["low10"] = l.shift().rolling(10).min()
    s["rsi2"] = _rsi_wilder(c, 2)
    s["ibs"] = ((c - l) / rng).where(rng > 0)
    s["ubah"] = (c / c.shift() - 1) * 100
    atas200 = c > s["sma200"]
    sig = {
        "rsi2": (s["rsi2"] < 10) & atas200,
        "ibs": (s["ibs"] < 0.2) & atas200,
        "tinggi52": (c > h.shift().rolling(250).max()) & (rv >= 1.5),
        "donchian": (c > h.shift().rolling(20).max()) & (rv >= 1.5),
        "nr7": (rng <= rng.rolling(7).min()) & (rng > 0) & (c > s["sma50"]),
        "golden": (s["sma20"] > s["sma50"]) & (s["sma20"].shift() <= s["sma50"].shift()),
        "pantul": s["ubah"] <= -7,
    }
    if asing is not None and len(asing):
        a = asing.reindex(df.index.normalize()).set_axis(df.index)
        net5, nilai5 = a["net"].rolling(5).sum(), a["nilai"].rolling(5).sum()
        if asing_terakhir:  # data asing terbit sesudah bursa tutup: hari ini pakai angka terakhir yang ada
            net5, nilai5, a = net5.ffill(limit=2), nilai5.ffill(limit=2), a.ffill(limit=2)
        s["asing5"] = net5 / nilai5
        net20, nilai20 = a["net"].rolling(20).sum(), a["nilai"].rolling(20).sum()
        if asing_terakhir:
            net20, nilai20 = net20.ffill(limit=2), nilai20.ffill(limit=2)
        sig["asing20"] = (net20 / nilai20 >= 0.05) & (a["net"] > 0)
        sig["asing"] = (s["asing5"] >= 0.10) & (a["net"] > 0)
        sig["rsi2_asing"] = sig["rsi2"] & (s["asing5"] > 0)
    else:
        sig["asing"] = sig["rsi2_asing"] = sig["asing20"] = pd.Series(False, index=df.index)
    if dengan_skor:
        from scripts.uji_balik import skor  # rumus skor yang sama dengan aplikasi
        nilai_skor = skor(df)
        for k in ("bsjp", "daytrade", "swing"):
            sig[k] = nilai_skor[k] >= 70
    for k, x in sig.items():
        s[k] = x.fillna(False)
    if dengan_pola:
        for k, x in pola(df).items():
            s[f"pola_{k}"] = x
    return s


def hari_ini(df, kode=None, skor_bsjp=None):
    """(strategi aktif di candle terakhir, pola di candle terakhir). skor_bsjp: skor BSJP yang sudah dihitung."""
    if len(df) < 60:
        return [], []
    akhir = hitung(df.tail(260), baca_asing(kode) if kode else None, dengan_pola=False, dengan_skor=False, asing_terakhir=True).iloc[-1]
    strategi = [k for k, v in STRATEGI.items() if not v.get("kartu") and k != "bsjp" and bool(akhir[k])]
    if skor_bsjp is not None and skor_bsjp >= 70:
        strategi.append("bsjp")
    pola_akhir = {k: bool(v.iat[-1]) for k, v in pola(df.tail(15)).items()}
    return strategi, [k for k in POLA if pola_akhir[k]]
