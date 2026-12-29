"""Pengaman server: batas permintaan per alamat, tolak kiriman dari situs lain, dan header keamanan."""
import time
from collections import defaultdict, deque

from flask import jsonify, request
from werkzeug.serving import WSGIRequestHandler

# (awalan alamat, permintaan per menit). Aturan pertama yang cocok dipakai.
BATAS = (
    ("/masuk", 20),
    ("/api/v1/telegram/nomor", 3), ("/api/v1/telegram/kode", 8), ("/api/v1/telegram/sandi", 8),
    ("/api/v1/broker/", 10), ("/api/v1/bandar", 30),  # memakai kuota kunci API
    ("/api/", 120),
    ("/", 600),  # halaman dan berkas
)
_catatan = defaultdict(deque)  # (ip, awalan) -> waktu permintaan 60 detik terakhir
HEADER = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    "Content-Security-Policy": "frame-ancestors 'none'; object-src 'none'; base-uri 'self'; form-action 'self'",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def terlalu_sering(ip, jalur, kini=None):
    kini = time.time() if kini is None else kini
    awalan, per_menit = next((a, n) for a, n in BATAS if jalur.startswith(a))
    if len(_catatan) > 5000:  # banyak alamat acak: buang yang sudah basi supaya memori tidak membengkak
        for k in [k for k, v in _catatan.items() if not v or kini - v[-1] > 60]:
            del _catatan[k]
    antre = _catatan[ip, awalan]
    while antre and kini - antre[0] >= 60:
        antre.popleft()
    if len(antre) >= per_menit:
        return True
    antre.append(kini)
    return False


def pasang(app):
    """Dipanggil sebelum masuk.pasang, supaya batas berlaku juga bagi yang belum login."""
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
    WSGIRequestHandler.version_string = lambda self: "web"  # jangan beri tahu versi server

    @app.before_request
    def saring():
        if terlalu_sering(request.remote_addr, request.path):
            return jsonify({"status": "error", "message": "Terlalu banyak permintaan. Coba lagi sebentar."}), 429, {"Retry-After": "60"}
        asal = request.headers.get("Origin")
        if request.method not in ("GET", "HEAD", "OPTIONS") and asal and asal != request.host_url.rstrip("/"):
            return jsonify({"status": "error", "message": "Permintaan dari halaman lain ditolak."}), 403
        return None

    @app.after_request
    def header(jawab):
        jawab.headers.update(HEADER)
        if request.is_secure:
            jawab.headers["Strict-Transport-Security"] = "max-age=31536000"
        return jawab
