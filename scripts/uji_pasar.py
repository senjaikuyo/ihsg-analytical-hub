"""Uji balik aturan di core_engine.pasar_lain untuk kripto dan emas.

    .venv\\Scripts\\python scripts/uji_pasar.py
Hasil: public/js/uji-pasar.js. Keputusan diambil di penutupan, transaksi di pembukaan berikutnya.
Biaya beli+jual: kripto 0,5%, emas 0,1%. Bunga menginap (swap) tidak dihitung.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR))

from core_engine.pasar_lain import ATURAN, KRIPTO, balik, posisi, unduh  # noqa: E402
from core_engine.tulis import tulis_aman  # noqa: E402


def satu(df, kunci, biaya, mulai, akhir):
    """(daftar hasil % per transaksi, pertumbuhan per tahun %, penurunan terdalam %) dalam rentang."""
    pegang = posisi(*ATURAN[kunci][2](df)).shift(1, fill_value=False)  # berlaku sejak pembukaan besok
    o = df["Open"]
    ret = (o.shift(-1) - o) / o.abs()
    ganti = pegang.astype(int).diff().fillna(0).abs()
    harian = (ret.where(pegang, 0) - ganti * biaya / 200).fillna(0)
    bagian = harian[(harian.index >= mulai) & (harian.index < akhir)]
    if len(bagian) < 200:
        return None
    nilai = (1 + bagian).cumprod()
    tahun = (bagian.index[-1] - bagian.index[0]).days / 365.25
    masuk = df.index[(pegang & ~pegang.shift(1, fill_value=False)).to_numpy()]
    keluar = df.index[(~pegang & pegang.shift(1, fill_value=False)).to_numpy()]
    hasil = []
    for a in masuk:
        lanjut = keluar[keluar > a]
        if len(lanjut) and mulai <= a < akhir:
            hasil.append(float((o[lanjut[0]] - o[a]) / abs(o[a]) * 100) - biaya)
    return hasil, float(nilai.iloc[-1] ** (1 / tahun) - 1) * 100, float((nilai / nilai.cummax() - 1).min()) * 100


def rangkum(data, kunci, biaya, mulai, akhir):
    isi = [x for x in (satu(df, kunci, biaya, mulai, akhir) for df in data) if x]
    t = np.array([r for x in isi for r in x[0]])
    if not len(t):
        return None
    return {"n": len(t), "menang": round(float((t > 0).mean() * 100), 1), "rata": round(float(t.mean()), 2),
            "tahunan": round(float(np.mean([x[1] for x in isi])), 1), "turun": round(float(np.mean([x[2] for x in isi])), 1)}


def pegang_terus(data, mulai, akhir):
    isi = []
    for df in data:
        c = df["Close"][(df.index >= mulai) & (df.index < akhir)]
        if len(c) >= 200:
            tahun = (c.index[-1] - c.index[0]).days / 365.25
            isi.append((((c.iloc[-1] / c.iloc[0]) ** (1 / tahun) - 1) * 100, ((c / c.cummax() - 1).min()) * 100))
    return {"tahunan": round(float(np.mean([a for a, _ in isi])), 1), "turun": round(float(np.mean([b for _, b in isi])), 1)}


def uji(data, biaya, mulai, tengah, short=False):
    jauh = pd.Timestamp("2100-01-01")
    mulai, tengah = pd.Timestamp(mulai), pd.Timestamp(tengah)
    pakai = [balik(d) for d in data] if short else data
    hasil = {}
    for k in ATURAN:
        semua = rangkum(pakai, k, biaya, mulai, jauh)
        if semua:
            hasil[k] = {**semua, "awal": rangkum(pakai, k, biaya, mulai, tengah), "akhir": rangkum(pakai, k, biaya, tengah, jauh)}
    return hasil


def emas_panjang():
    import yfinance as yf
    d = yf.download("GC=F", start="2004-01-01", interval="1d", auto_adjust=False, progress=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.droplevel(1)
    return d[["Open", "High", "Low", "Close"]].dropna()


def main():
    kripto = [unduh(k) for k in KRIPTO]
    emas, lama = unduh("PAXG", "2020-09-01"), emas_panjang()
    jauh = pd.Timestamp("2100-01-01")
    hasil = {
        "diperbarui": pd.Timestamp.now().strftime("%Y-%m-%d"),
        "aturan": {k: {"nama": v[0], "isi": v[1]} for k, v in ATURAN.items()},
        "kripto": {"biaya": 0.5, "mulai": "2019", "tengah": "2023", "beli": uji(kripto, 0.5, "2019-10-01", "2023-01-01"),
                   "pegang": pegang_terus(kripto, pd.Timestamp("2019-10-01"), jauh)},
        "emas": {"biaya": 0.1, "mulai": "2005", "tengah": "2016", "beli": uji([lama], 0.1, "2005-01-01", "2016-01-01"),
                 "jual": uji([lama], 0.1, "2005-01-01", "2016-01-01", short=True),
                 "pegang": pegang_terus([lama], pd.Timestamp("2005-01-01"), jauh),
                 "paxg": uji([emas], 0.1, "2021-07-01", "2024-01-01")},
    }
    tulis_aman(AKAR / "public" / "js" / "uji-pasar.js", "window.UJI_PASAR = " + json.dumps(hasil, separators=(",", ":")) + ";\n")
    for nama, isi in (("KRIPTO", hasil["kripto"]["beli"]), ("EMAS beli", hasil["emas"]["beli"]), ("EMAS jual", hasil["emas"]["jual"]), ("PAXG", hasil["emas"]["paxg"])):
        print(f"\n== {nama}\n{'aturan':11} {'n':>5} {'menang':>6} {'rata':>6} {'thn%':>6} {'turun':>6} | awal thn% menang | akhir thn% menang")
        for k, h in sorted(isi.items(), key=lambda x: -x[1]["tahunan"]):
            a, b = h["awal"] or {}, h["akhir"] or {}
            print(f"{k:11} {h['n']:5} {h['menang']:6} {h['rata']:6} {h['tahunan']:6} {h['turun']:6} | {a.get('tahunan')} {a.get('menang')} | {b.get('tahunan')} {b.get('menang')}")
    print("\npegang terus: kripto", hasil["kripto"]["pegang"], "emas", hasil["emas"]["pegang"])


if __name__ == "__main__":
    main()
