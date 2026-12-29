"""Jalankan halaman, API, dan sinkron otomatis di laptop.

    .venv\\Scripts\\python jalankan.py                  (hanya laptop ini)
    .venv\\Scripts\\python jalankan.py wifi             (laptop ini dan HP di WiFi yang sama)
"""
import os
import socket
import sys
import threading
import time
from pathlib import Path

from flask import jsonify, send_from_directory
from werkzeug.serving import make_server

from api.index import app
from api.broker_form import bp as rute_broker
from api.pasar_lain import bp as rute_pasar_lain
from api.telegram_form import bp as rute_telegram
from api import aman, masuk
from core_engine import sinkron

PUBLIK = Path(__file__).resolve().parent / "public"
app.register_blueprint(rute_telegram)
app.register_blueprint(rute_broker)
app.register_blueprint(rute_pasar_lain)
aman.pasang(app)
masuk.pasang(app)


@app.get("/api/v1/status")
def status():
    return jsonify(sinkron.keadaan)


@app.get("/")
@app.get("/<path:berkas>")
def halaman(berkas="index.html"):
    return send_from_directory(PUBLIK, berkas)


LAMBAT = ["market/analysis", "global", "obligasi", "berita", "sebutan", "pasar/kripto", "pasar/emas"]


def hangatkan():
    """Ambil data yang lambat sebelum ada yang membuka halamannya."""
    time.sleep(90)  # biarkan sinkron awal selesai dulu; berbarengan membuat memori server penuh
    while True:
        for jalur in LAMBAT:
            try:
                with app.test_request_context(f"/api/v1/{jalur}"):
                    app.dispatch_request()
            except Exception as e:  # sumber luar gagal tidak boleh mematikan server
                print(f"hangatkan {jalur}: {type(e).__name__}")
        time.sleep(240)


def ip_wifi():
    """Alamat laptop di jaringan lokal. Tidak ada data yang dikirim."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("192.168.255.255", 1))
        return s.getsockname()[0]


if __name__ == "__main__":
    os.umask(0o077)  # berkas baru (sesi Telegram, riwayat) hanya untuk pemiliknya
    # make_server tidak punya konsol debug, jadi tidak ada yang bisa menjalankan kode dari jaringan.
    alamat = ["0.0.0.0"] if "0.0.0.0" in sys.argv else dict.fromkeys(["127.0.0.1", *(ip_wifi() if a == "wifi" else a for a in sys.argv[1:])])
    server = [make_server(a, 8010, app, threaded=True) for a in alamat]
    sinkron.mulai()
    threading.Thread(target=hangatkan, daemon=True).start()
    for s in server:
        threading.Thread(target=s.serve_forever, daemon=True).start()
        print(f"http://{s.host}:8010", flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
