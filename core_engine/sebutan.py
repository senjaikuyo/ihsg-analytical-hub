"""Saham yang paling sering disebut di kanal Telegram pilihan dan berita, 24 jam terakhir.

Telegram dibaca lewat API resmi (Telethon) memakai akun pemilik app. Yang dihitung
hanya kode saham; isi pesan tidak disimpan.
"""
import asyncio
import json
import re
import threading
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from core_engine import alasan

AKAR = Path(__file__).resolve().parent.parent
SESI = AKAR / ".data" / "telegram"
KANAL = AKAR / ".data" / "telegram_kanal.json"

# Kode yang juga kata biasa: hanya dihitung bila ditulis $KODE, #KODE, atau (KODE).
KATA = {"BANK", "DATA", "CITY", "GOLD", "FILM", "NAIK", "BUKA", "SAME", "HOPE", "LIFE", "BEST", "CARE",
        "FOOD", "GOOD", "HOME", "LAND", "MARK", "OPEN", "SOFT", "MAIN", "JAYA", "BOSS", "PLAN", "SAFE",
        "TRUE", "WOOD", "ZONE", "ASLI", "BIKE", "CASH", "DEAL", "EAST", "FAST", "FUND", "GAIN", "HALO",
        "IDEA", "KING", "LUCK", "MINE", "NICE", "PEAK", "POOL", "PURE", "REAL", "RISE", "STAR", "TECH",
        "AGAR", "AKSI", "AMAN", "ANDA", "AREA", "AUTO", "BACA", "BAIK", "BELI", "BUAT", "CHIP", "CITA", "COAL",
        "COCO", "COIN", "CUAN", "DAYA", "EMAS", "ENAK", "HOKI", "IKAN", "KOIN", "KOTA", "LINK", "LIVE", "MARI",
        "MINA", "PADA", "POLA", "SATU", "SINI", "TOOL", "UANG"}
POLA = re.compile(r"([$#(]?)\b([A-Z]{4})\b")


def baca_env():
    try:
        baris = (AKAR / ".env").read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return {}
    pasangan = (b.split("=", 1) for b in baris if "=" in b and not b.lstrip().startswith("#"))
    return {k.strip(): v.strip().strip("\"'") for k, v in pasangan}


def kunci_telegram():
    env = baca_env()
    api_id, api_hash = env.get("TELEGRAM_API_ID", ""), env.get("TELEGRAM_API_HASH", "")
    return (int(api_id), api_hash) if api_id.isdigit() and api_hash else None


def kode_dalam(teks, daftar):
    """Kode saham yang disebut dalam satu teks, masing-masing dihitung sekali."""
    return {kode for tanda, kode in POLA.findall(teks or "") if kode in daftar and (tanda or kode not in KATA)}


TOPIK = [(nama, re.compile(pola, re.I)) for nama, pola in [
    ("Dividen", r"dividen"),
    ("Kinerja", r"\blaba\b|\brugi\b|pendapatan|kinerja"),
    ("Aksi korporasi", r"akuisisi|merger|rights? issue|private placement|stock split|buyback|tender offer|\bIPO\b"),
    ("Teknikal", r"breakout|target price|\bTP\b|\bARA\b|\bARB\b|support|resist"),
    ("Pengumuman bursa", r"suspensi|suspend|\bUMA\b|unusual market"),
    ("Asing dan bandar", r"\basing\b|bandar|akumulasi|distribusi|net (buy|sell)"),
]]


def kutip(teks, kode, batas=160):
    """Potongan pendek di sekitar kode saham, tanpa tautan."""
    teks = " ".join(re.sub(r"https?://\S+", "", teks).split())
    if len(teks) <= batas:
        return teks
    awal = max(0, teks.find(kode) - batas // 3)
    potong = teks[awal:awal + batas].strip()
    return ("..." if awal else "") + potong + ("..." if awal + batas < len(teks) else "")


def hitung(teks_bersumber, daftar, batas=20):
    """[(sumber, teks)] menjadi daftar saham, diurutkan dari yang paling sering disebut."""
    jumlah, sumber, sebutan = Counter(), defaultdict(Counter), defaultdict(list)
    for nama, teks in dict.fromkeys(teks_bersumber):  # kanal yang terbaca dua jalan dihitung sekali
        kode_pesan = kode_dalam(teks, daftar)
        for kode in kode_pesan:
            jumlah[kode] += 1
            sumber[kode][nama] += 1
            sebutan[kode].append((len(kode_pesan), nama, teks))
    hasil = []
    for k, n in sorted(jumlah.items(), key=lambda x: (-x[1], x[0]))[:batas]:
        topik = Counter(t for _, _, teks in sebutan[k] for t, pola in TOPIK if pola.search(teks))
        # Pesan yang hanya membahas sedikit saham lebih menjelaskan daripada daftar panjang.
        kutipan, terpakai = [], set()
        for _, nama, teks in sorted(sebutan[k], key=lambda x: x[0]):
            potongan = kutip(teks, k)
            if nama not in terpakai and potongan not in [x["teks"] for x in kutipan]:
                kutipan.append({"sumber": nama, "teks": potongan})
                terpakai.add(nama)
            if len(kutipan) == 2:
                break
        # Nada hanya dibaca dari pesan yang membahas sedikit saham; daftar panjang tidak bicara soal satu saham.
        khusus = [teks for banyak, _, teks in sebutan[k] if banyak <= 3]
        suara = Counter(alasan.nada(teks) for teks in khusus)
        hasil.append({"positif": suara[1], "negatif": suara[-1],
                      "waspada": any(alasan.WASPADA.search(teks) for teks in khusus), "kode": k, "jumlah": n, "topik": [t for t, _ in topik.most_common(2)], "kutipan": kutipan,
                      "sumber": [{"nama": s, "jumlah": m} for s, m in sumber[k].most_common()]})
    return hasil


_kunci = threading.Lock()
_simpan = {"waktu": None, "kanal": None, "pesan": []}


async def _ambil(api_id, api_hash, kanal, sejak):
    from telethon import TelegramClient

    klien = TelegramClient(str(SESI), api_id, api_hash, flood_sleep_threshold=30)
    await klien.connect()
    try:
        if not await klien.is_user_authorized():
            return None
        await klien.get_dialogs()  # agar id kanal dikenali
        pesan = []
        for k in kanal:
            async for m in klien.iter_messages(k["id"], limit=1000):
                if m.date < sejak:
                    break
                if m.message:
                    pesan.append((k["nama"], m.message))
        return pesan
    finally:
        await klien.disconnect()


def pesan_telegram():
    """(pesan, keterangan). keterangan berisi langkah berikutnya bila Telegram belum siap."""
    kunci = kunci_telegram()
    if not kunci:
        return [], "Telegram belum disambungkan. Buka halaman Setelan."
    try:
        kanal = json.loads(KANAL.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kanal = []
    if not kanal:
        return [], "Masuk dan pilih kanal di halaman Setelan."
    with _kunci:
        sekarang = datetime.now(timezone.utc)
        if _simpan["kanal"] == kanal and _simpan["waktu"] and sekarang - _simpan["waktu"] < timedelta(minutes=10):
            return _simpan["pesan"], None
        try:
            pesan = asyncio.run(asyncio.wait_for(_ambil(*kunci, kanal, sekarang - timedelta(hours=24)), 90))
        except Exception as e:  # jaringan, kunci salah, batas laju: banyak bentuknya
            print(f"telegram: {type(e).__name__}: {e}")
            return [], f"Telegram gagal dibaca ({type(e).__name__}). Dicoba lagi saat halaman dimuat ulang."
        if pesan is None:
            return [], "Sesi Telegram belum masuk. Buka halaman Setelan."
        _simpan.update(waktu=sekarang, kanal=kanal, pesan=pesan)
        return pesan, None
