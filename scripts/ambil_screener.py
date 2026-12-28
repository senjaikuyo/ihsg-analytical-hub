"""Ambil data harian semua saham BEI dari yfinance lalu hitung indikator dan skor.

    .venv\\Scripts\\python scripts/ambil_screener.py
Hasil: public/data/screener.js. Daftar emiten dan sektor dari risan/saham-id.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core_engine import riwayat  # noqa: E402
from core_engine.ringkas import ringkas, unduh_harian  # noqa: E402
from scripts.ambil_asing import AKAR, SALINAN, baca, unduh  # noqa: E402

HASIL = AKAR / "public" / "data" / "screener.js"
KELOMPOK = 150


def main():
    unduh()
    emiten = {e["code"]: e for e in baca(SALINAN / "data" / "idx" / "stocks.csv") if e["status"] == "active"}
    kode = sorted(emiten)
    saham, mentah = [], {}
    for i in range(0, len(kode), KELOMPOK):
        for k, df in unduh_harian(kode[i:i + KELOMPOK], period="3y").items():
            mentah[k] = df[["Open", "High", "Low", "Close", "Volume"]]
            saham.append({"kode": k, "nama": emiten[k]["name"], "sektor": emiten[k]["sector"], **ringkas(df)})
        print(f"{min(i + KELOMPOK, len(kode))}/{len(kode)}", flush=True)
    if not saham:
        raise SystemExit("Tidak ada data dari Yahoo Finance; file lama dibiarkan.")
    terakhir = max(s["tanggal"] for s in saham)
    aktif = sorted((s for s in saham if s.pop("tanggal") == terakhir), key=lambda s: s["kode"])
    if len(aktif) < len(saham) // 2:
        raise SystemExit(f"Hanya {len(aktif)} dari {len(saham)} saham punya data {terakhir}; file lama dibiarkan.")
    riwayat.simpan(terakhir, {s["kode"]: (s["nama"], mentah[s["kode"]]) for s in aktif})
    HASIL.parent.mkdir(parents=True, exist_ok=True)
    HASIL.write_text("window.SCREENER = " + json.dumps({"tanggal": terakhir, "saham": aktif}, separators=(",", ":")) + ";\n",
                     encoding="utf-8")
    print(f"{len(aktif)} saham diperdagangkan pada {terakhir}; {len(kode) - len(aktif)} tanpa data di sesi itu")


if __name__ == "__main__":
    main()
