"""Form Telegram di halaman Setelan.

Hanya didaftarkan oleh jalankan.py (server di laptop), tidak ikut ke Vercel.
api_hash, kode masuk, dan sandi tidak pernah dikirim balik ke halaman atau dicetak.
"""
import asyncio
import json
import re

from flask import Blueprint, jsonify, request

from api import masuk
from core_engine import kanal_publik, sebutan

bp = Blueprint("telegram_form", __name__, url_prefix="/api/v1/telegram")

_masuk = {}  # nomor dan hash kode, hanya selama proses masuk

PESAN = {
    "ApiIdInvalidError": "api_id atau api_hash salah.",
    "PhoneNumberInvalidError": "Telegram menolak nomor ini sebagai nomor tidak sah (PHONE_NUMBER_INVALID). Formatnya sudah diterima form; cek digit yang lebih atau kurang dengan nomor di profil Telegram-mu.",
    "PhoneCodeInvalidError": "Kode salah.",
    "PhoneCodeExpiredError": "Kode sudah kedaluwarsa. Minta kode baru.",
    "PasswordHashInvalidError": "Kata sandi salah.",
    "PhoneNumberBannedError": "Nomor ini diblokir Telegram.",
    "PhoneNumberFloodError": "Nomor ini terlalu sering diminta kodenya. Coba lagi besok.",
}


class Tolak(Exception):
    def __init__(self, pesan, status=400):
        super().__init__(pesan)
        self.status = status


def isian():
    """Tanpa PIN atas pilihan pemilik app. Situs lain di browser tetap ditolak."""
    asal = request.headers.get("Origin")
    # Host harus alamat angka atau localhost, agar nama domain orang lain tidak bisa diarahkan ke sini.
    # Bila login aktif, permintaan sudah lolos api/masuk.py, jadi nama domain sendiri boleh.
    host_sah = masuk.aktif() or re.fullmatch(r"(localhost|\d+(\.\d+){3})(:\d+)?", request.host)
    if not host_sah or (asal and asal != request.host_url.rstrip("/")):
        raise Tolak("Permintaan dari halaman lain ditolak.", 403)
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise Tolak("Permintaan tidak dikenali.")
    return data


def simpan_env(baru):
    """Ganti atau tambah baris di .env tanpa menyentuh baris lain."""
    berkas = sebutan.AKAR / ".env"
    try:
        lama = berkas.read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        lama = []
    sisa = [b for b in lama if b.split("=", 1)[0].strip() not in baru]
    berkas.write_text("\n".join([*sisa, *(f"{k}={v}" for k, v in baru.items())]) + "\n", encoding="utf-8")
    berkas.chmod(0o600)


def dengan_klien(kerja):
    """Jalankan kerja(klien) pada sesi Telegram, bergantian dengan pembaca sebutan."""
    kunci = sebutan.kunci_telegram()
    if not kunci:
        raise Tolak("Isi api_id dan api_hash dulu.")

    async def jalan():
        from telethon import TelegramClient

        sebutan.SESI.parent.mkdir(exist_ok=True)
        klien = TelegramClient(str(sebutan.SESI), *kunci, flood_sleep_threshold=0)
        await klien.connect()
        try:
            return await kerja(klien)
        finally:
            await klien.disconnect()

    with sebutan._kunci:
        try:
            return asyncio.run(asyncio.wait_for(jalan(), 60))
        except Tolak:
            raise
        except Exception as e:  # hanya nama galat: isinya bisa memuat nomor atau kode
            nama = type(e).__name__
            print(f"telegram: {nama}")
            if nama == "FloodWaitError":
                raise Tolak(f"Terlalu sering mencoba. Telegram meminta menunggu {e.seconds // 60 + 1} menit.", 429)
            raise Tolak(PESAN.get(nama, f"Telegram menolak ({nama})."), 502)


def pilihan_kanal():
    try:
        return json.loads(sebutan.KANAL.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


@bp.errorhandler(Tolak)
def tolak(e):
    return jsonify({"pesan": str(e)}), e.status


@bp.post("/status")
def status():
    isian()
    masuk = False
    if sebutan.kunci_telegram() and sebutan.SESI.with_suffix(".session").exists():
        async def cek(klien):
            return await klien.is_user_authorized()
        masuk = dengan_klien(cek)
    return jsonify({"kunci": bool(sebutan.kunci_telegram()), "masuk": masuk,
                    "kanal": [k["nama"] for k in pilihan_kanal()]})


@bp.post("/kunci")
def simpan_kunci():
    data = isian()
    baru = {"TELEGRAM_API_ID": str(data.get("api_id", "")).strip(),
            "TELEGRAM_API_HASH": str(data.get("api_hash", "")).strip()}
    if not re.fullmatch(r"\d{4,12}", baru["TELEGRAM_API_ID"]):
        raise Tolak("api_id hanya berisi angka.")
    if not re.fullmatch(r"[0-9a-fA-F]{32}", baru["TELEGRAM_API_HASH"]):
        raise Tolak("api_hash harus 32 karakter, angka dan huruf a sampai f.")
    simpan_env(baru)
    return jsonify({"ok": True})


@bp.post("/nomor")
def kirim_kode():
    nomor = re.sub(r"[\s-]", "", str(isian().get("nomor", "")))
    if not re.fullmatch(r"\+\d{8,15}", nomor):
        raise Tolak("Tulis nomor dengan kode negara, misalnya +62812...")

    async def minta(klien):
        return (await klien.send_code_request(nomor)).phone_code_hash

    _masuk.update(nomor=nomor, hash=dengan_klien(minta))
    return jsonify({"ok": True})


@bp.post("/kode")
def masuk_kode():
    kode = re.sub(r"\D", "", str(isian().get("kode", "")))
    if not _masuk:
        raise Tolak("Minta kode dulu.")

    async def masuk(klien):
        from telethon.errors import SessionPasswordNeededError
        try:
            await klien.sign_in(_masuk["nomor"], kode, phone_code_hash=_masuk["hash"])
        except SessionPasswordNeededError:
            return True
        return False

    sandi = dengan_klien(masuk)
    if not sandi:
        _masuk.clear()
    return jsonify({"sandi": sandi})


@bp.post("/sandi")
def masuk_sandi():
    sandi = str(isian().get("sandi", ""))
    if not sandi:
        raise Tolak("Isi kata sandinya.")

    async def masuk(klien):
        await klien.sign_in(password=sandi)

    dengan_klien(masuk)
    _masuk.clear()
    return jsonify({"ok": True})


async def semua_kanal(klien):
    if not await klien.is_user_authorized():
        raise Tolak("Belum masuk Telegram.")
    return [{"id": d.id, "nama": d.name} async for d in klien.iter_dialogs() if d.is_channel]


@bp.post("/kanal")
def daftar_kanal():
    isian()
    dipilih = {k["id"] for k in pilihan_kanal()}
    # id dikirim sebagai teks: id Telegram bisa melebihi ketelitian angka JavaScript.
    return jsonify([{"id": str(k["id"]), "nama": k["nama"], "dipilih": k["id"] in dipilih}
                    for k in dengan_klien(semua_kanal)])


@bp.post("/simpan")
def simpan_kanal():
    ids = isian().get("id")
    if not isinstance(ids, list):
        raise Tolak("Permintaan tidak dikenali.")
    pilih = [k for k in dengan_klien(semua_kanal) if str(k["id"]) in ids]
    sebutan.KANAL.write_text(json.dumps(pilih, ensure_ascii=False), encoding="utf-8")
    sebutan._simpan.update(waktu=None, kanal=None, pesan=[])
    return jsonify({"jumlah": len(pilih)})


@bp.post("/publik")
def kanal_web():
    isian()
    return jsonify(kanal_publik.daftar())


@bp.post("/publik/tambah")
def tambah_kanal_web():
    nama = kanal_publik.rapikan(isian().get("nama", ""))
    if not nama:
        raise Tolak("Isi nama kanal atau tautannya, misalnya t.me/namakanal.")
    try:
        judul, pesan = kanal_publik.ambil_halaman(nama)
    except (OSError, ValueError):
        raise Tolak("Halaman kanal tidak bisa dibuka. Coba lagi.", 502)
    if not pesan:
        raise Tolak("Tidak ada pesan yang bisa dibaca. Kanalnya privat, grup, atau namanya salah.")
    kanal = [k for k in kanal_publik.daftar() if k["nama"].lower() != nama.lower()]
    kanal_publik.simpan([*kanal, {"nama": nama, "judul": judul or nama}])
    return jsonify(kanal_publik.daftar())


@bp.post("/publik/hapus")
def hapus_kanal_web():
    nama = str(isian().get("nama", ""))
    kanal_publik.simpan([k for k in kanal_publik.daftar() if k["nama"] != nama])
    return jsonify(kanal_publik.daftar())

