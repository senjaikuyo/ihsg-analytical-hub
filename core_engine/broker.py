"""Broker summary dari API IDX Edge PRO (arjum.com), pihak ketiga.

Kunci API milik pemilik app, dibaca dari .env (IDX_API_KEY) dan tidak pernah dicetak.
Dulu memakai halaman Indo Premier; lihat docs/sumber-data.md.
"""
import json
import urllib.error
import urllib.parse
import urllib.request

from core_engine.sebutan import baca_env

ALAMAT = "https://arjum.com/api"


class TidakTersedia(Exception):
    pass


def kunci():
    return baca_env().get("IDX_API_KEY", "")


def minta(jalur, isian=None, pakai=None):
    pakai = pakai or kunci()
    if not pakai:
        raise TidakTersedia("Kunci API broker belum diisi. Isi di Setelan.")
    url = f"{ALAMAT}/{jalur}" + (f"?{urllib.parse.urlencode(isian)}" if isian else "")
    permintaan = urllib.request.Request(url, headers={"X-API-Key": pakai, "Accept": "application/json", "User-Agent": "ihsg-hub/1.0"})
    try:
        with urllib.request.urlopen(permintaan, timeout=20) as r:
            return json.loads(r.read(3_000_000))
    except urllib.error.HTTPError as e:
        sebab = {401: "Kunci API ditolak.", 403: "Akses ditolak penyedia (HTTP 403).",
                 404: "Data tidak ada di penyedia.", 429: "Kuota harian penyedia habis atau terlalu cepat."}
        raise TidakTersedia(sebab.get(e.code, f"Penyedia broker bermasalah (HTTP {e.code})."))
    except (OSError, ValueError):
        raise TidakTersedia("Penyedia broker tidak merespons.")


def olah(d):
    """Ubah jawaban penyedia ke bentuk yang dipakai halaman. Volume dalam lembar, ditampilkan per lot."""
    daftar = d.get("brokers") or []
    if not daftar:
        raise TidakTersedia("Penyedia tidak punya data broker untuk tanggal ini.")

    def sisi(awal):
        aktif = sorted((b for b in daftar if (b.get(f"{awal}val") or 0) > 0), key=lambda b: -b[f"{awal}val"])
        return [{"broker": b["broker_code"], "jenis": b.get("broker_name"), "nilai": b[f"{awal}val"],
                 "lot": round((b.get(f"{awal}vol") or 0) / 100),
                 "rata": round(b[f"{awal}val"] / b[f"{awal}vol"]) if b.get(f"{awal}vol") else None} for b in aktif[:10]]

    return {"pembeli": sisi("b"), "penjual": sisi("s"),
            "total_nilai": sum(b.get("bval") or 0 for b in daftar),
            "total_lembar": sum(b.get("bvol") or 0 for b in daftar),
            "mulai": d.get("broker_start_date"), "akhir": d.get("broker_end_date")}


def ambil(kode, mulai, akhir):
    """mulai, akhir: objek date. Net asing diambil terpisah (flow=F)."""
    isian = {"start_date": mulai.isoformat(), "end_date": akhir.isoformat(), "all_data": "true"}
    hasil = olah(minta(f"broker-summary/{kode}", isian))
    try:
        asing = minta(f"broker-summary/{kode}", {**isian, "flow": "F"}).get("brokers") or []
        hasil["asing_bersih"] = sum((b.get("bval") or 0) - (b.get("sval") or 0) for b in asing) if asing else None
    except TidakTersedia:
        hasil["asing_bersih"] = None
    return hasil


def olah_besar(d):
    """Bandar besar: broker dengan beli bersih (dan jual bersih) terbanyak sepanjang periode.

    rata = harga rata-rata semua pembelian (atau penjualan) broker itu, bukan hanya selisihnya.
    """
    daftar = d.get("brokers") or []
    if not daftar:
        raise TidakTersedia("Penyedia tidak punya data broker untuk periode ini.")
    bersih = lambda b: (b.get("bvol") or 0) - (b.get("svol") or 0)
    total = sum(b.get("bvol") or 0 for b in daftar)

    def sisi(awal, arah):
        pilih = sorted((b for b in daftar if bersih(b) * arah > 0 and b.get(f"{awal}vol")), key=lambda b: -bersih(b) * arah)[:5]
        tiga = pilih[:3]
        lembar = sum(b[f"{awal}vol"] for b in tiga)
        return {"rata": round(sum(b[f"{awal}val"] for b in tiga) / lembar) if lembar else None,
                "porsi": round(sum(abs(bersih(b)) for b in tiga) / total * 100, 1) if total else None,
                "broker": [{"broker": b["broker_code"], "jenis": b.get("broker_name"),
                            "lot_bersih": round(abs(bersih(b)) / 100),
                            "rata": round(b[f"{awal}val"] / b[f"{awal}vol"])} for b in pilih]}

    return {"akumulasi": sisi("b", 1), "distribusi": sisi("s", -1), "total_lembar": total,
            "mulai": d.get("broker_start_date"), "akhir": d.get("broker_end_date")}


def ambil_besar(kode, mulai, akhir):
    """Satu permintaan saja ke penyedia."""
    return olah_besar(minta(f"broker-summary/{kode}",
                            {"start_date": mulai.isoformat(), "end_date": akhir.isoformat(), "all_data": "true"}))
