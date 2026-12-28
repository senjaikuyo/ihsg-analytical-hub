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

AKAR = Path(__file__).resolve().parent.parent
SESI = AKAR / ".data" / "telegram"
KANAL = AKAR / ".data" / "telegram_kanal.json"

# Kode yang juga kata biasa: hanya dihitung bila ditulis $KODE, #KODE, atau (KODE).
KATA = {"BANK", "DATA", "CITY", "GOLD", "FILM", "NAIK", "BUKA", "SAME", "HOPE", "LIFE", "BEST", "CARE",
        "FOOD", "GOOD", "HOME", "LAND", "MARK", "OPEN", "SOFT", "MAIN", "JAYA", "BOSS", "PLAN", "SAFE",
        "TRUE", "WOOD", "ZONE", "ASLI", "BIKE", "CASH", "DEAL", "EAST", "FAST", "FUND", "GAIN", "HALO",
        "IDEA", "KING", "LUCK", "MINE", "NICE", "PEAK", "POOL", "PURE", "REAL", "RISE", "STAR", "TECH"}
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


def hitung(teks_bersumber, daftar, batas=20):
    """[(sumber, teks)] menjadi daftar saham, diurutkan dari yang paling sering disebut."""
    jumlah, sumber = Counter(), defaultdict(Counter)
    for nama, teks in teks_bersumber:
        for kode in kode_dalam(teks, daftar):
            jumlah[kode] += 1
            sumber[kode][nama] += 1
    urut = sorted(jumlah.items(), key=lambda x: (-x[1], x[0]))[:batas]
    return [{"kode": k, "jumlah": n, "sumber": [{"nama": s, "jumlah": m} for s, m in sumber[k].most_common()]}
            for k, n in urut]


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
        return [], "Isi TELEGRAM_API_ID dan TELEGRAM_API_HASH di berkas .env di laptop."
    try:
        kanal = json.loads(KANAL.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        kanal = []
    if not kanal:
        return [], "Jalankan masuk-telegram.bat di laptop untuk masuk dan memilih kanal."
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
            return [], "Sesi Telegram belum masuk. Jalankan masuk-telegram.bat di laptop."
        _simpan.update(waktu=sekarang, kanal=kanal, pesan=pesan)
        return pesan, None
