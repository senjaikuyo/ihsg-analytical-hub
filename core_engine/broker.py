"""Broker summary dari Indo Premier (IPOT), untuk pemakaian pribadi.

Pembacaan halaman diport dari github.com/fzn0x/idx (lisensi MIT, hak cipta penulisnya),
src/providers/ipot/parse.rs.
"""
import re
import urllib.parse
import urllib.request

ALAMAT = "https://www.indopremier.com/module/saham/include/data-brokersummary.php"
PENGALI = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}
JENIS = {"local": "lokal", "foreign": "asing", "bumn": "BUMN"}


class TidakTersedia(Exception):
    pass


def angka(teks):
    """'1.6 M' -> 1600000.0 (di IPOT M = juta, B = miliar)."""
    teks = teks.strip().replace(",", "")
    if not teks:
        return None
    pengali = PENGALI.get(teks[-1].upper())
    try:
        return round(float(teks[:-1] if pengali else teks) * (pengali or 1))
    except ValueError:
        return None


def baca(html):
    badan = re.search(r"<tbody>(.*?)</tbody>", html, re.S)
    if not badan:
        raise TidakTersedia("Halaman IPOT tidak berisi tabel.")
    pembeli, penjual = [], []
    for baris in badan[1].split("</tr>"):
        sel = re.findall(r"<td[^>]*>(.*?)</td>", baris, re.S)
        if len(sel) < 9:
            continue
        for daftar, mulai in ((pembeli, 0), (penjual, 5)):
            kode = re.sub(r"<[^>]+>", "", sel[mulai]).replace("&nbsp;", " ").strip().upper()
            if not re.fullmatch(r"[A-Z0-9]{2}", kode):
                continue
            kelas = re.search(r'class="text-(local|foreign|bumn)"', sel[mulai])
            lot, nilai, rata = (angka(re.sub(r"<[^>]+>", "", x)) for x in sel[mulai + 1:mulai + 4])
            daftar.append({"broker": kode, "jenis": JENIS[kelas[1]] if kelas else None,
                           "lot": lot, "nilai": nilai, "rata": rata})

    def kaki(label):
        m = re.search(re.escape(label) + r"\s*([^<]*)<", html)
        return angka(m[1]) if m else None

    return {"pembeli": pembeli, "penjual": penjual, "total_nilai": kaki("T. Val :"),
            "total_lot": kaki("T.Lot :"), "asing_bersih": kaki("F. NVal :"), "rata": kaki("Avg :")}


def ambil(kode, mulai, akhir):
    """mulai, akhir: objek date."""
    url = ALAMAT + "?" + urllib.parse.urlencode({
        "code": kode, "start": mulai.strftime("%m/%d/%Y"), "end": akhir.strftime("%m/%d/%Y"),
        "fd": "all", "board": "all"})
    permintaan = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(permintaan, timeout=15) as r:
            html = r.read(1_000_000).decode("utf-8", "replace")
    except OSError as e:
        kode_http = getattr(e, "code", None)
        raise TidakTersedia(f"Indo Premier tidak merespons{f' (HTTP {kode_http})' if kode_http else ''}.")
    return baca(html)
