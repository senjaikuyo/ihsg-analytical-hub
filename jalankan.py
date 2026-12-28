"""Jalankan halaman dan API dalam satu server di laptop.

    .venv\\Scripts\\python jalankan.py                  (hanya laptop ini)
    .venv\\Scripts\\python jalankan.py 192.168.1.6      (bisa dibuka HP di WiFi yang sama)
"""
import sys
from pathlib import Path

from flask import send_from_directory

from api.index import app

PUBLIK = Path(__file__).resolve().parent / "public"


@app.get("/")
@app.get("/<path:berkas>")
def halaman(berkas="index.html"):
    return send_from_directory(PUBLIK, berkas)


if __name__ == "__main__":
    alamat = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    # debug harus mati: konsol debug Flask bisa menjalankan kode dari jaringan.
    app.run(host=alamat, port=8010, debug=False, threaded=True)
