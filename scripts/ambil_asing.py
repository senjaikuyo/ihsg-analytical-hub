"""Ambil data harian dari github.com/risan/saham-id lalu hitung net asing per saham.

Jalankan dari folder proyek:  python scripts/ambil_asing.py
Hasil: public/data/asing.js (dibaca halaman asing.html). Hanya butuh Python dan git.
"""
import csv
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core_engine.tulis import tulis_aman  # noqa: E402

AKAR = Path(__file__).resolve().parent.parent
REPO = "https://github.com/risan/saham-id.git"
SALINAN = AKAR / ".data" / "saham-id"
HASIL = AKAR / "public" / "data" / "asing.js"
RENTANG = (1, 5, 20)
FOLDER = ("data/idx/prices", "data/indices", "data/financials", "data/corporate-actions/dividends")


def git(*argumen, di=None):
    subprocess.run(["git", *argumen], cwd=di, check=True)


def unduh():
    """Hanya folder data/idx yang diambil, bukan seluruh repo."""
    if not (SALINAN / ".git").exists():
        SALINAN.parent.mkdir(parents=True, exist_ok=True)
        git("clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", REPO, str(SALINAN))
        git("sparse-checkout", "set", *FOLDER, di=SALINAN)
    else:
        git("sparse-checkout", "set", *FOLDER, di=SALINAN)
        git("fetch", "-q", "--depth", "1", "origin", di=SALINAN)
        git("reset", "-q", "--hard", "FETCH_HEAD", di=SALINAN)


def baca(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def angka(teks):
    return float(teks or 0)


def net_asing(baris):
    """Net lembar dan perkiraan rupiah (lembar x harga rata-rata hari itu)."""
    lembar = rupiah = 0.0
    for b in baris:
        net = angka(b["foreign_buy"]) - angka(b["foreign_sell"])
        volume = angka(b["volume"])
        harga = angka(b["value"]) / volume if volume else angka(b["close"])
        lembar += net
        rupiah += net * harga
    return [int(lembar), int(rupiah)]


def olah():
    data = SALINAN / "data" / "idx"
    emiten = {e["code"]: e for e in baca(data / "stocks.csv") if e["status"] == "active"}
    harga = {kode: baca(p) for kode in emiten if (p := data / "prices" / f"{kode}.csv").exists()}
    harga = {kode: baris for kode, baris in harga.items() if baris}
    # Kalender bursa diambil dari tanggal yang benar-benar ada di data.
    tanggal = sorted({b["date"] for baris in harga.values() for b in baris[-60:]})

    saham = []
    for kode, baris in sorted(harga.items()):
        akhir = baris[-1]
        if akhir["date"] != tanggal[-1]:
            continue  # tidak ada data di sesi terakhir (misalnya disuspensi)
        sebelum = angka(akhir["previous"])
        saham.append({
            "kode": kode,
            "nama": emiten[kode]["name"],
            "harga": angka(akhir["close"]),
            "persen": round((angka(akhir["close"]) / sebelum - 1) * 100, 2) if sebelum else 0,
            "net": {str(n): net_asing([b for b in baris if b["date"] >= tanggal[-n:][0]]) for n in RENTANG},
        })
    return {"tanggal": tanggal[-1], "saham": saham}


def perbarui():
    unduh()
    hasil = olah()
    tulis_aman(HASIL, "window.ASING = " + json.dumps(hasil, separators=(",", ":")) + ";\n")
    print(f"asing: {len(hasil['saham'])} saham, data sampai {hasil['tanggal']}", flush=True)


if __name__ == "__main__":
    perbarui()
