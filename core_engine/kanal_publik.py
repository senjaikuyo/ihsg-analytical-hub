"""Pesan 24 jam terakhir dari halaman web kanal Telegram publik (t.me/s/nama), tanpa login."""
import html
import json
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from core_engine.sebutan import AKAR

BERKAS = AKAR / ".data" / "kanal_publik.json"
NAMA = re.compile(r"[A-Za-z][A-Za-z0-9_]{3,31}")
_simpan = {}  # nama -> (waktu ambil, pesan)


def daftar():
    try:
        return json.loads(BERKAS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def simpan(kanal):
    BERKAS.parent.mkdir(exist_ok=True)
    BERKAS.write_text(json.dumps(kanal, ensure_ascii=False), encoding="utf-8")


def rapikan(isian):
    """Terima nama, @nama, atau tautan t.me; None bila bukan nama kanal yang sah."""
    nama = re.sub(r"^(https?://)?(t\.me/)?(s/)?@?", "", str(isian).strip()).split("/")[0].split("?")[0]
    return nama if NAMA.fullmatch(nama) else None


def urai(halaman):
    """(judul kanal, [(nomor, waktu, teks)]) dari HTML t.me/s."""
    judul = re.search(r'<meta property="og:title" content="([^"]*)"', halaman)
    pesan = []
    for blok in halaman.split('class="tgme_widget_message_wrap')[1:]:
        nomor = re.search(r'data-post="[^"/]+/(\d+)"', blok)
        waktu = re.search(r'<time datetime="([^"]+)"[^>]*class="time"', blok)
        teks = re.search(r'class="tgme_widget_message_text js-message_text"[^>]*>(.*?)</div>', blok, re.S)
        if not (nomor and waktu):
            continue
        isi = ""
        if teks:
            isi = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", teks.group(1))))
        pesan.append((int(nomor.group(1)), datetime.fromisoformat(waktu.group(1)), isi))
    return html.unescape(judul.group(1)) if judul else "", pesan


def ambil_halaman(nama, sebelum=None):
    url = f"https://t.me/s/{nama}" + (f"?before={sebelum}" if sebelum else "")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=15) as r:
        return urai(r.read(3_000_000).decode("utf-8", "replace"))


def pesan_kanal(nama):
    sekarang = datetime.now(timezone.utc)
    if nama in _simpan and sekarang - _simpan[nama][0] < timedelta(minutes=10):
        return _simpan[nama][1]
    sejak, sebelum, hasil = sekarang - timedelta(hours=24), None, []
    try:
        for _ in range(10):  # sekitar 20 pesan per halaman
            judul, pesan = ambil_halaman(nama, sebelum)
            hasil += [(judul or nama, teks) for _, waktu, teks in reversed(pesan) if teks and waktu >= sejak]
            if not pesan or min(w for _, w, _ in pesan) < sejak:
                break
            sebelum = min(n for n, _, _ in pesan)
    except (OSError, ValueError) as e:
        print(f"kanal publik {nama}: {type(e).__name__}")
        return []
    _simpan[nama] = (sekarang, hasil)
    return hasil


def semua_pesan():
    nama = [k["nama"] for k in daftar()]
    if not nama:
        return []
    with ThreadPoolExecutor(4) as kolam:
        return [p for hasil in kolam.map(pesan_kanal, nama) for p in hasil]
