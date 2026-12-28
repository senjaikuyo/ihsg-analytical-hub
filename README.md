# IHSG Hub

Screener saham BEI pribadi.

## Jalankan di laptop

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts/ambil_screener.py
.venv\Scripts\python scripts/ambil_asing.py
.venv\Scripts\python jalankan.py
```

Buka http://127.0.0.1:8010. Untuk HP di WiFi yang sama: `jalankan.py <IP-laptop>`.

Uji mesin rumus: `.venv\Scripts\python scripts/cek_rumus.py`.

Data screener, rumus, dan net asing adalah cuplikan: jalankan lagi kedua skrip `ambil_*` setelah bursa tutup.

Sumber: Yahoo Finance (harga, fundamental), risan/saham-id (daftar emiten, net asing),
widget TradingView (grafik), imbal hasil obligasi dari TradingView (titik akses tidak resmi,
bisa berubah), RSS CNBC Indonesia, Antara, Kontan, IDX Channel (berita), Indo Premier (broker summary). Catatan uji sumber ada di `docs/sumber-data.md`.
