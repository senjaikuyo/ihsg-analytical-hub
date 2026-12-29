"""Ambil data harian semua saham BEI dari yfinance lalu hitung indikator dan skor.

    .venv\\Scripts\\python scripts/ambil_screener.py
Hasil: public/data/screener.js. Daftar emiten dan sektor dari risan/saham-id.
jalankan.py memanggil ini sendiri secara berkala.
"""
import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core_engine import riwayat, sumber_tv  # noqa: E402
from core_engine.ringkas import ringkas, unduh_harian  # noqa: E402
from core_engine.tulis import tulis_aman  # noqa: E402
from scripts.ambil_asing import AKAR, SALINAN, baca, unduh  # noqa: E402

HASIL = AKAR / "public" / "data" / "screener.js"
KELOMPOK = 150
WIB = timezone(timedelta(hours=7))


def daftar_emiten():
    berkas = SALINAN / "data" / "idx" / "stocks.csv"
    if not berkas.exists():
        unduh()
    return {e["code"]: e for e in baca(berkas) if e["status"] == "active"}


def gabung(lama, baru):
    df = pd.concat([lama, baru])
    return df[~df.index.duplicated(keep="last")].sort_index()


def perbarui(penuh=True):
    """penuh: ambil 3 tahun. Ringan: ambil 5 hari lalu gabung ke riwayat tersimpan."""
    emiten = daftar_emiten()
    kode = sorted(emiten)
    lama = riwayat.baca()
    if sumber_tv.aktif():
        mentah = dari_tradingview(kode, lama, penuh)
        return simpan(emiten, lama, mentah, penuh)
    penuh = penuh or lama is None
    mentah = {} if penuh else {k: df for k, (_, df) in lama["saham"].items()}
    masuk = 0
    for i in range(0, len(kode), KELOMPOK):
        for k, df in unduh_harian(kode[i:i + KELOMPOK], period="3y" if penuh else "5d").items():
            df = df[["Open", "High", "Low", "Close", "Volume"]]
            if not penuh and k in mentah:
                df = gabung(mentah[k], df)
            elif lama and k in lama["saham"]:
                # Yahoo kadang menghilangkan hari terakhir; jangan sampai data mundur.
                simpanan = lama["saham"][k][1]
                df = pd.concat([df, simpanan[simpanan.index > df.index[-1]]])
            mentah[k] = df
            masuk += 1
    if masuk < len(kode) // 2:
        raise RuntimeError(f"Yahoo hanya memberi {masuk} dari {len(kode)} saham; data lama dibiarkan.")

    simpan(emiten, lama, mentah, penuh)


def dari_tradingview(kode, lama, penuh):
    """Riwayat tersimpan ditambah candle hari ini. penuh: sekalian tambal hari yang bolong."""
    if lama is None:
        raise RuntimeError("Riwayat belum ada. Salin .data/harian.pkl dari laptop.")
    hari_ini = sumber_tv.candle_hari_ini()
    if len(hari_ini) < len(kode) // 2:
        raise RuntimeError(f"TradingView hanya memberi {len(hari_ini)} dari {len(kode)} saham; data lama dibiarkan.")
    mentah = {}
    for k, (_, df) in lama["saham"].items():
        if penuh:
            df = sumber_tv.tambal_riwayat(df, k)
        if k in hari_ini:
            df = sumber_tv.sisipkan(df, dict([hari_ini[k]]))
        mentah[k] = df
    return mentah


def simpan(emiten, lama, mentah, penuh):
    """Hitung indikator dari riwayat, lalu tulis riwayat dan screener.js."""
    sekarang = datetime.now(WIB)
    akhir = {k: df.index[-1].strftime("%Y-%m-%d") for k, df in mentah.items() if k in emiten}
    hitung = Counter(akhir.values())
    terakhir = max(hitung)
    batas = terakhir
    # Saat bursa masih jalan, saham yang belum ditransaksikan hari ini tetap ditampilkan.
    berjalan = terakhir == sekarang.strftime("%Y-%m-%d") and sekarang.strftime("%H:%M") < "16:30"
    if berjalan or hitung[terakhir] < len(akhir) // 2:
        batas = max((t for t in hitung if t < terakhir), key=hitung.get, default=terakhir)
    aktif = sorted(k for k, t in akhir.items() if t >= batas)

    saham = []
    for k in aktif:
        s = {"kode": k, "nama": emiten[k]["name"], "sektor": emiten[k]["sector"], **ringkas(mentah[k], k)}
        del s["tanggal"]
        saham.append(s)
    cap = sekarang.isoformat(timespec="seconds")
    riwayat.simpan({"tanggal": terakhir, "diperbarui": cap, "penuh": cap if penuh else lama["penuh"],
                    "aktif": set(aktif), "saham": {k: (emiten[k]["name"], df) for k, df in mentah.items() if k in emiten}})
    tulis_aman(HASIL, "window.SCREENER = " + json.dumps(
        {"tanggal": terakhir, "diperbarui": cap, "saham": saham}, separators=(",", ":")) + ";\n")
    print(f"screener: {len(saham)} saham, data {terakhir} ({'penuh' if penuh else 'ringan'})", flush=True)


if __name__ == "__main__":
    perbarui()
