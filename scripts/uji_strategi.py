"""Uji balik strategi dan pola candle hasil riset, pada riwayat harga BEI yang tersimpan.

    .venv\\Scripts\\python scripts/uji_strategi.py
Hasil: docs/uji-strategi.md dan public/js/uji.js (dipakai halaman, ikut disimpan di git).
Aturan masuk dan keluar ditulis di DAFTAR. Biaya beli dan jual 0,4%.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR))

from core_engine import riwayat  # noqa: E402
from core_engine.sinyal import POLA, STRATEGI, baca_asing, hitung  # noqa: E402
from core_engine.tulis import tulis_aman  # noqa: E402

BIAYA = 0.40
M = 1e9


def transaksi(df, sinyal, masuk, keluar, tahan):
    """Daftar (tanggal, hasil %) tanpa posisi bertumpuk di satu saham.

    masuk: 'tutup' (beli di harga penutupan hari sinyal) atau 'buka' (pembukaan besok).
    keluar: 'buka1' jual di pembukaan besok; 'tutup' jual di penutupan hari ke-`tahan`;
            fungsi(i_masuk, i) -> True bila keluar di penutupan hari i.
    """
    o, c = df["Open"].to_numpy(), df["Close"].to_numpy()
    idx = np.flatnonzero(sinyal.to_numpy())
    hasil, bebas = [], -1
    n = len(df)
    for i in idx:
        if i <= bebas:
            continue
        mulai = i if masuk == "tutup" else i + 1
        if mulai >= n:
            continue
        harga = c[i] if masuk == "tutup" else o[i + 1]
        if keluar == "buka1":
            j = i + 1
            if j >= n:
                continue
            jual = o[j]
        else:
            akhir = min(mulai + tahan, n - 1) if masuk == "buka" else min(i + tahan, n - 1)
            if akhir <= i or (masuk == "buka" and akhir < mulai):
                continue
            j = akhir
            if callable(keluar):
                for k in range(i + 1 if masuk == "tutup" else mulai, akhir + 1):
                    if keluar(df, k):
                        j = k
                        break
            jual = c[j]
        if not (harga > 0 and jual > 0):
            continue
        r = (jual / harga - 1) * 100
        if abs(r) > 60:  # data rusak atau aksi korporasi
            continue
        hasil.append((df.index[i], df.index[j], r - BIAYA, masuk, keluar == "buka1"))
        bebas = j
    return hasil


class Pasar:
    """Hasil rata-rata semua saham likuid bila dibeli dan dijual dengan cara dan tanggal yang sama."""

    def __init__(self, buka, tutup, likuid):
        self.tanggal = {t: i for i, t in enumerate(tutup.index)}
        self.o, self.c, self.l = buka.to_numpy(), tutup.to_numpy(), likuid.to_numpy()
        self._ingat = {}

    def hasil(self, a, b, masuk, keluar_buka):
        kunci = (a, b, masuk, keluar_buka)
        if kunci not in self._ingat:
            ia, ib = self.tanggal[a], self.tanggal[b]
            if ia + 1 >= len(self.o):
                self._ingat[kunci] = np.nan
            else:
                beli = self.c[ia] if masuk == "tutup" else self.o[ia + 1]
                jual = self.o[ia + 1] if keluar_buka else self.c[ib]
                with np.errstate(divide="ignore", invalid="ignore"):
                    r = (jual / beli - 1) * 100
                r = r[self.l[ia] & np.isfinite(r) & (np.abs(r) <= 60)]
                self._ingat[kunci] = float(r.mean()) if len(r) else np.nan
        return self._ingat[kunci]


def ringkas(baris, pasar):
    """'lebih' = hasil sebelum biaya dikurangi hasil rata-rata pasar dengan cara dan tanggal yang sama."""
    if not baris:
        return None
    r = np.array([x for _, _, x, _, _ in baris])
    acuan = np.array([pasar.hasil(a, b, m, kb) for a, b, _, m, kb in baris])
    untung, rugi = r[r > 0].sum(), -r[r < 0].sum()
    waktu = pd.DatetimeIndex([t for t, _, _, _, _ in baris])
    tahun = pd.Series(r, index=waktu).groupby(lambda t: t.year).mean()
    lebih = pd.Series(r + BIAYA - acuan, index=waktu).dropna()
    lebih_tahun = lebih.groupby(lambda t: t.year).mean()
    return {"n": len(r), "menang": round(float((r > 0).mean() * 100), 1), "rata": round(float(r.mean()), 2),
            "median": round(float(np.median(r)), 2), "pf": round(float(untung / rugi), 2) if rugi else None,
            "tahun": {int(k): round(float(v), 2) for k, v in tahun.items()},
            "lebih": round(float(lebih.mean()), 2), "p_lebih": round(float((lebih > 0).mean() * 100), 1), "lebih_tahun": {int(k): round(float(v), 2) for k, v in lebih_tahun.items()}}


def nilai(s):
    """Baik: untung setelah biaya dan mengalahkan pasar tiap tahun. Unggul: kalah biaya tapi mengalahkan pasar tiap tahun."""
    if not s or s["n"] < 100:
        return "Sampel kecil"
    tiap_tahun = all(v > 0 for v in s["lebih_tahun"].values())
    if s["rata"] > 0.3 and (s["pf"] or 0) >= 1.2 and tiap_tahun:
        return "Baik"
    if s["lebih"] > 0.3 and tiap_tahun:
        return "Unggul dari pasar"
    if s["rata"] > 0 and (s["pf"] or 0) >= 1:
        return "Tipis"
    return "Buruk"


def main():
    saham = riwayat.baca()["saham"]
    kumpul = {k: [] for k in [*STRATEGI, *POLA, "acak5", "acak1"]}
    panel_o, panel_c, panel_l = {}, {}, {}
    for kode, (_, df) in saham.items():
        df = df.dropna(subset=["Open", "High", "Low", "Close"])
        if len(df) < 260:
            continue
        df = df[df["Volume"] > 0]
        if len(df) < 260:
            continue
        s = hitung(df, baca_asing(kode))
        likuid = (s["nilai_rata"] >= 5 * M) & (df["Close"] >= 100)
        panel_o[kode], panel_c[kode], panel_l[kode] = df["Open"], df["Close"], likuid
        for k, st in STRATEGI.items():
            kumpul[k] += transaksi(s, s[k] & likuid, st["masuk"], st["keluar"], st["tahan"])
        for k in POLA:
            kumpul[k] += transaksi(s, s[f"pola_{k}"] & likuid, "buka", "tutup", 5)
        semua = likuid & (np.arange(len(df)) % 5 == 0)
        kumpul["acak5"] += transaksi(s, semua, "buka", "tutup", 5)
        kumpul["acak1"] += transaksi(s, likuid, "tutup", "buka1", 1)
    tutup = pd.DataFrame(panel_c).sort_index()
    pasar = Pasar(pd.DataFrame(panel_o).reindex(tutup.index), tutup, pd.DataFrame(panel_l).reindex(tutup.index).fillna(False).astype(bool))
    hasil = {k: ringkas(v, pasar) for k, v in kumpul.items()}
    for k in hasil:
        if hasil[k]:
            hasil[k]["nilai"] = nilai(hasil[k])
    awal = min(df.index[0] for _, df in saham.values()).date()
    akhir = max(df.index[-1] for _, df in saham.values()).date()

    def baris(nama, s):
        if not s:
            return f"| {nama} | 0 | | | | | | |"
        th = ", ".join(f"{t}: {v:+.2f}%" for t, v in s["tahun"].items())
        lb = ", ".join(f"{t}: {v:+.2f}%" for t, v in s["lebih_tahun"].items())
        return f"| {nama} | {s['n']:,} | {s['menang']:.1f}% | {s['rata']:+.2f}% | {s['pf']} | {th} | {s['lebih']:+.2f}% ({lb}) | {s.get('nilai', '')} |"

    kop = ["| Nama | Transaksi | Menang | Rata-rata setelah biaya | Profit factor | Per tahun | Selisih dari pasar, sebelum biaya | Nilai |", "|---|---|---|---|---|---|---|---|"]
    isi = [f"# Uji balik strategi dan pola candle\n\n{len(saham)} saham, {awal} sampai {akhir}. Hanya saham dengan rata-rata transaksi "
           f"Rp5 M per hari dan harga 100 ke atas. Biaya beli dan jual {BIAYA}% sudah dipotong.\n",
           "## Strategi\n", *kop, *[baris(f"{v['nama']} ({v['aturan']})", hasil[k]) for k, v in STRATEGI.items()],
           baris("Pembanding: beli acak, tahan 5 hari", hasil["acak5"]), baris("Pembanding: beli tutup, jual buka besok, semua hari", hasil["acak1"]),
           "\n## Pola candle (beli pembukaan besok, jual penutupan hari ke-5)\n", *kop,
           *[baris(f"{v['nama']} ({'naik' if v['arah'] > 0 else 'turun' if v['arah'] < 0 else 'netral'})", hasil[k]) for k, v in POLA.items()],
           baris("Pembanding: beli acak, tahan 5 hari", hasil["acak5"]),
           "\n## Cara membaca\n\n- Pola turun dinilai bagus kalau hasil beli sesudahnya **lebih buruk** dari pembanding (artinya peringatannya benar).\n"
           "- Hanya saham yang masih aktif sekarang, jadi hasil cenderung terlalu bagus. Selip harga, antrean, ARA/ARB tidak dihitung.\n"
           "- Sampel saling berkaitan karena banyak saham bergerak bersamaan.\n"]
    (AKAR / "docs" / "uji-strategi.md").write_text("\n".join(isi), encoding="utf-8", newline="\n")
    tulis_aman(AKAR / "public" / "js" / "uji.js", "window.UJI = " + json.dumps(
        {"periode": [str(awal), str(akhir)], "biaya": BIAYA, "hasil": hasil,
         "aturan": {k: v["aturan"] for k, v in STRATEGI.items()}, "sumber": {k: v["sumber"] for k, v in STRATEGI.items()}}, separators=(",", ":")) + ";\n")
    print("\n".join(isi))


if __name__ == "__main__":
    main()
