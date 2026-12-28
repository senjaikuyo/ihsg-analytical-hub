"""Jalankan halaman, API, dan sinkron otomatis di laptop.

    .venv\\Scripts\\python jalankan.py                  (hanya laptop ini)
    .venv\\Scripts\\python jalankan.py 192.168.1.6      (laptop ini dan HP di WiFi yang sama)
"""
import sys
import threading
from pathlib import Path

from flask import jsonify, send_from_directory
from werkzeug.serving import make_server

from api.index import app
from core_engine import sinkron

PUBLIK = Path(__file__).resolve().parent / "public"


@app.get("/api/v1/status")
def status():
    return jsonify(sinkron.keadaan)


@app.get("/")
@app.get("/<path:berkas>")
def halaman(berkas="index.html"):
    return send_from_directory(PUBLIK, berkas)


if __name__ == "__main__":
    # make_server tidak punya konsol debug, jadi tidak ada yang bisa menjalankan kode dari jaringan.
    server = [make_server(a, 8010, app, threaded=True) for a in dict.fromkeys(["127.0.0.1", *sys.argv[1:]])]
    sinkron.mulai()
    for s in server:
        threading.Thread(target=s.serve_forever, daemon=True).start()
        print(f"http://{s.host}:8010", flush=True)
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
