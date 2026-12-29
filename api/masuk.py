"""Login satu akun, tanpa pendaftaran.

Aktif bila LOGIN_USER dan LOGIN_HASH ada (di .env atau variabel lingkungan); dibuat dengan
scripts/buat_login.py. LOGIN_WAJIB=1 (server publik) membuat app menolak jalan tanpa akun.
Sandi tidak pernah disimpan, hanya sidiknya.
"""
import hashlib
import html
import os
import secrets
import time
from datetime import timedelta
from pathlib import Path

from flask import jsonify, redirect, request, session
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import check_password_hash

ENV = Path(__file__).resolve().parent.parent / ".env"
BEBAS = {"/masuk", "/pilih", "/css/theme.css", "/css/style.css", "/js/tema.js"}
BATAS, JENDELA = 5, 600  # salah 5 kali: tunggu 10 menit
_salah = {}  # ip -> waktu percobaan gagal

HALAMAN = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Masuk | IHSG Hub</title>
<link rel="stylesheet" href="/css/theme.css"><link rel="stylesheet" href="/css/style.css"><script src="/js/tema.js"></script></head>
<body><main style="position:fixed;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:12px;padding:16px;overflow:auto">
<form class="kartu" method="post" action="/masuk?pasar={pasar}" aria-label="Masuk" style="display:flex;flex-direction:column;gap:12px;width:100%;max-width:340px;margin:0">
<input class="cari" name="nama" placeholder="Nama pengguna" aria-label="Nama pengguna" autocomplete="username" autocapitalize="none" required autofocus>
<input class="cari" name="sandi" type="password" placeholder="Kata sandi" aria-label="Kata sandi" autocomplete="current-password" required>
<button class="tombol tekan">Masuk</button></form>
<p class="sub turun" role="alert" style="margin:0;text-align:center">{pesan}</p></main></body></html>"""


TUJUAN = {"saham": "/", "kripto": "/pasar.html?jenis=kripto", "emas": "/pasar.html?jenis=emas"}
PILIHAN = [("saham", "Saham", "Bursa Efek Indonesia"), ("kripto", "Kripto", "Bitcoin dan koin besar"), ("emas", "Emas", "XAUUSD")]

PILIH = """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Pilih pasar | IHSG Hub</title>
<link rel="stylesheet" href="/css/theme.css"><link rel="stylesheet" href="/css/style.css"><script src="/js/tema.js"></script></head>
<body><main style="position:fixed;inset:0;display:flex;justify-content:center;align-items:center;padding:16px;overflow:auto">
<nav class="grup" aria-label="Pilih pasar" style="width:100%;max-width:340px">{isi}</nav></main></body></html>"""


def nilai(nama):
    if os.environ.get(nama):
        return os.environ[nama]
    try:
        for baris in ENV.read_text(encoding="utf-8-sig").splitlines():
            k, _, v = baris.partition("=")
            if k.strip() == nama:
                return v.strip()
    except OSError:
        pass
    return ""


def aktif():
    return bool(nilai("LOGIN_USER") and nilai("LOGIN_HASH"))


def _sidik():
    """Ganti sandi = semua sesi lama keluar."""
    return hashlib.sha256(nilai("LOGIN_HASH").encode()).hexdigest()[:16]


def pasang(app):
    wajib = nilai("LOGIN_WAJIB") == "1"
    if wajib and not (aktif() and nilai("LOGIN_SECRET")):
        raise SystemExit("LOGIN_WAJIB=1 tapi akun belum dibuat. Jalankan: python scripts/buat_login.py")
    if wajib:  # di belakang Caddy/Nginx: alamat dan https asli dibaca dari header proxy
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
    app.secret_key = nilai("LOGIN_SECRET") or secrets.token_hex(32)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      SESSION_COOKIE_SECURE=wajib, PERMANENT_SESSION_LIFETIME=timedelta(days=30))

    @app.before_request
    def jaga():
        if not aktif() or request.path in BEBAS or session.get("sidik") == _sidik():
            return None
        if request.path.startswith("/api/"):
            return jsonify({"status": "error", "message": "Masuk dulu."}), 401
        return redirect("/pilih")

    @app.get("/pilih")
    def pilih():
        isi = "".join(f'<a class="baris" href="/masuk?pasar={k}"><span class="g"><span class="hl">{n}</span><span class="sub">{s}</span></span></a>'
                      for k, n, s in PILIHAN)
        return PILIH.replace("{isi}", isi)

    @app.route("/masuk", methods=["GET", "POST"])
    def masuk():
        pasar = request.args.get("pasar")
        pasar = pasar if pasar in TUJUAN else "saham"  # hanya tujuan yang dikenal
        if not aktif() or (request.method == "GET" and session.get("sidik") == _sidik()):
            return redirect(TUJUAN[pasar])
        pesan = ""
        if request.method == "POST":
            ip, kini = request.remote_addr, time.time()
            gagal = _salah[ip] = [t for t in _salah.get(ip, []) if kini - t < JENDELA]
            if len(gagal) >= BATAS:
                pesan = "Terlalu banyak percobaan. Tunggu 10 menit."
            else:
                nama_benar = secrets.compare_digest(request.form.get("nama", "").encode(), nilai("LOGIN_USER").encode())
                sandi_benar = check_password_hash(nilai("LOGIN_HASH"), request.form.get("sandi", ""))
                if nama_benar and sandi_benar:
                    _salah.pop(ip, None)
                    session.clear()
                    session.permanent = True
                    session["sidik"] = _sidik()
                    return redirect(TUJUAN[pasar])
                gagal.append(kini)
                pesan = "Nama atau kata sandi salah."
        return HALAMAN.replace("{pasar}", pasar).replace("{pesan}", html.escape(pesan)), 200, {"Cache-Control": "no-store"}

    @app.get("/api/v1/akun")
    def akun():
        return jsonify({"login": aktif()})

    @app.post("/keluar")
    def keluar():
        session.clear()
        return redirect("/pilih")
