"""Uji balik skor BSJP, Daytrade, dan Swing pada riwayat harga yang tersimpan.

    .venv\\Scripts\\python scripts/uji_balik.py
Cara beli dan jual (skor dihitung dari penutupan hari t):
    BSJP     beli di penutupan hari t, jual di pembukaan t+1
    Daytrade beli di pembukaan t+1, jual di penutupan t+1
    Swing    beli di pembukaan t+1, jual di penutupan t+5 atau t+20
Hasil ditulis ke docs/uji-balik.md.
"""
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR))

from core_engine import riwayat  # noqa: E402
from core_engine.strategy import analyze_strategy  # noqa: E402

M = 1e9
BIAYA = 0.40  # persen, beli dan jual, perkiraan umum sekuritas ritel
AWAL = 60     # candle pertama dipakai untuk pemanasan indikator


def skor(df):
    """Versi sekaligus-semua-hari dari core_engine.strategy (dicocokkan di cek())."""
    c, o, h, l, v = df["Close"], df["Open"], df["High"], df["Low"], df["Volume"].fillna(0)
    rentang = h - l
    posisi = ((c - l) / rentang).where(rentang > 0, 0.5)
    ubah = (c / c.shift() - 1) * 100
    d = c.diff()
    rsi = 100 - 100 / (1 + d.clip(lower=0).rolling(14).mean() / (-d.clip(upper=0)).rolling(14).mean())
    s5, s20, s50 = (c.rolling(n).mean() for n in (5, 20, 50))
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean() / c * 100
    rata = v.shift().rolling(20).mean()
    ada_rv = (rata > 0) & (v > 0)
    rv = (v / rata).where(ada_rv)
    nilai, nilai_rata = v * c, (v * c).rolling(20).mean()
    jauh, bulan = (c / s20 - 1) * 100, (c / c.shift(20) - 1) * 100

    def pilih(*pasangan):
        return pd.Series(np.select([k for k, _ in pasangan], [p for _, p in pasangan], 0), index=df.index)

    def jadi(poin, maks, sepi, batas):
        s = (poin / maks * 100).round()
        return s.where(~(sepi & (s > batas)), batas)

    bsjp = (pilih((posisi >= .8, 25), (posisi >= .6, 15), (posisi >= .4, 5))
            + pilih((rv >= 2, 25), (rv >= 1.5, 20), (rv >= 1, 10))
            + pilih(((ubah >= 1) & (ubah <= 7), 20), ((ubah > 0) & (ubah < 1), 10), ((ubah > 7) & (ubah <= 15), 8))
            + pilih((c > s5, 10)) + pilih((c > s20, 5))
            + pilih(((rsi >= 50) & (rsi <= 70), 15), ((rsi >= 40) & (rsi <= 80), 7)))
    harian = (pilih((nilai >= 50 * M, 30), (nilai >= 20 * M, 22), (nilai >= 5 * M, 12))
              + pilih(((atr >= 3) & (atr <= 8), 25), ((atr >= 2) & (atr <= 12), 15), (atr >= 1, 7))
              + pilih((rv >= 1.5, 20), (rv >= 1, 12), (rv >= .7, 5))
              + pilih((c > s5, 10)) + pilih((posisi >= .6, 10)) + pilih((ubah > 0, 5)))
    swing = (pilih((c > s20, 15)) + pilih((s20 > s50, 20)) + pilih((s20 > s20.shift(5), 10))
             + pilih(((rsi >= 45) & (rsi <= 65), 15), ((rsi >= 40) & (rsi <= 75), 7))
             + pilih(((jauh >= 0) & (jauh <= 5), 20), ((jauh > 5) & (jauh <= 10), 10), ((jauh >= -3) & (jauh < 0), 8))
             + pilih((bulan > 0, 10)) + pilih((rv >= 1, 10)))
    return pd.DataFrame({
        "bsjp": jadi(bsjp, np.where(ada_rv, 100, 75), nilai < 5 * M, 40),
        "daytrade": jadi(harian, np.where(ada_rv, 100, 80), nilai < M, 30),
        "swing": jadi(swing, np.where(ada_rv, 100, 90), nilai_rata < 2 * M, 40),
        "nilai": nilai,
    })


def cek(saham, n=400):
    """Pastikan skor uji balik sama dengan skor yang tampil di aplikasi."""
    acak = random.Random(1)
    kode = [k for k, (_, df) in saham.items() if len(df) > AWAL + 1]
    for _ in range(n):
        df = saham[acak.choice(kode)][1]
        i = acak.randrange(AWAL, len(df))
        asli = analyze_strategy(df.iloc[:i + 1])
        cepat = skor(df.iloc[:i + 1]).iloc[-1]
        for k, v in asli.items():
            assert v["score"] == cepat[k], (k, str(df.index[i].date()), v["score"], cepat[k])


def kumpulkan(saham):
    bagian = []
    for _, df in saham.values():
        if len(df) <= AWAL + 1:
            continue
        s = skor(df)
        o, c, v = df["Open"].where(df["Open"] > 0), df["Close"], df["Volume"]
        besok = v.shift(-1) > 0
        hasil = {"bsjp": (o.shift(-1) / c - 1, 1), "daytrade": (c.shift(-1) / o.shift(-1) - 1, 1),
                 "swing5": (c.shift(-5) / o.shift(-1) - 1, 5), "swing20": (c.shift(-20) / o.shift(-1) - 1, 20)}
        for k, (r, hari) in hasil.items():
            r = (r * 100).where(besok & (v > 0))
            # Lompatan di luar batas auto rejection dianggap data rusak atau aksi korporasi.
            s[f"r_{k}"] = r.where(r.abs() <= (35 if hari == 1 else 200))
        bagian.append(s.iloc[AWAL:])
    return pd.concat(bagian)


def tabel(data, kolom_skor, kolom_hasil):
    d = data[[kolom_skor, kolom_hasil]].dropna()
    s, r = d[kolom_skor], d[kolom_hasil]
    baris = []
    for nama, pilih in (("Kuat (70+)", s >= 70), ("Netral (40-69)", (s >= 40) & (s < 70)), ("Lemah (<40)", s < 40), ("Semua", s >= 0)):
        x = r[pilih]
        if len(x):
            baris.append(f"| {nama} | {len(x):,} | {(x > BIAYA).mean() * 100:.1f}% | {x.mean():+.2f}% | {x.median():+.2f}% | {x.mean() - BIAYA:+.2f}% |")
    return "\n".join(["| Kelompok | Sampel | Menang setelah biaya | Rata-rata | Median | Rata-rata setelah biaya |",
                      "|---|---|---|---|---|---|", *baris])


JUDUL = [("bsjp", "r_bsjp", "BSJP: tutup hari ini ke buka besok"), ("daytrade", "r_daytrade", "Daytrade: buka ke tutup besok"),
         ("swing", "r_swing5", "Swing: 5 hari bursa"), ("swing", "r_swing20", "Swing: 20 hari bursa")]


def main():
    saham = riwayat.baca()["saham"]
    cek(saham)
    data = kumpulkan(saham)
    likuid = data[data["nilai"] >= 5 * M]
    awal, akhir = data.index.min().date(), data.index.max().date()
    isi = [f"# Uji balik skor\n\n{len(saham)} saham, {awal} sampai {akhir}. Biaya beli dan jual dianggap {BIAYA}%. "
           "Menang = untung melebihi biaya.\n"]
    for judul, d in (("Semua saham", data), ("Hanya yang likuid (transaksi hari itu Rp5 M ke atas)", likuid)):
        isi.append(f"## {judul}\n")
        isi += [f"### {nama}\n\n{tabel(d, s, r)}\n" for s, r, nama in JUDUL]
    isi.append("## Per tahun, saham likuid: rata-rata setelah biaya, kelompok Kuat dibanding semua\n")
    for s, r, nama in JUDUL:
        d = likuid[[s, r]].dropna()
        baris = [f"| {t} | {g[g[s] >= 70][r].mean() - BIAYA:+.2f}% | {g[r].mean() - BIAYA:+.2f}% |" for t, g in d.groupby(d.index.year)]
        isi.append("\n".join([f"### {nama}\n", "| Tahun | Kuat | Semua |", "|---|---|---|", *baris, ""]))
    isi.append("## Keterbatasan\n\n- Hanya saham yang masih aktif sekarang, jadi hasil cenderung terlalu bagus.\n"
               "- Selip harga, antrean, ARA/ARB, dan suspensi tidak dihitung.\n"
               "- BSJP menganggap bisa membeli persis di harga penutupan.\n"
               "- Sampel saling berkaitan (banyak saham bergerak bersamaan), jadi selisih kecil tidak berarti.\n")
    (AKAR / "docs" / "uji-balik.md").write_text("\n".join(isi), encoding="utf-8", newline="\n")
    print("\n".join(isi))


if __name__ == "__main__":
    main()
