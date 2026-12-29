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

Di Windows cukup klik dua kali `jalankan-hp.bat`.

## Fitur

- Pasar: IHSG, skor strategi, saham naik, turun, dan teramai.
- Screener: saringan, net asing, rumus bawaan dan buatan sendiri.
- Detail saham: grafik, fundamental, net asing, bandarmologi (perlu API key arjum.com, diisi di Setelan).
- Pantauan: daftar saham, peringatan, dan portofolio (tersimpan per perangkat).
- Grafik, Global, Obligasi, Berita.
- Ringkasan harian, peta sektor, pola candle, kalender emiten, dan kalkulator posisi (dibuka dari menu Analisis).

## Paling sering disebut (Telegram)

1. Buat `api_id` dan `api_hash` di https://my.telegram.org, menu API development tools.
2. Buka halaman Setelan, lalu isi kunci, nomor, kode masuk, dan pilih kanal.

Form ini tanpa PIN: siapa pun di jaringan yang sama bisa memakainya. Jalankan server hanya di WiFi rumah.

Alternatif tanpa browser: isi `.env` (contoh: `.env.example`), lalu klik dua kali `masuk-telegram.bat`.

`.env` dan berkas sesi `.data/telegram.session` memberi akses ke akunmu. Jangan dibagikan.

Kanal publik bisa ditambahkan di Setelan tanpa login (dibaca dari `t.me/s/nama`). Tiap saham
menampilkan topik dan kutipan pendek dari pesan atau berita yang menyebutnya.

## Sinkron otomatis

Selama `jalankan.py` menyala:

- harga dan screener disinkron tiap 10 menit pada jam bursa (Yahoo sendiri tertunda 10 menit untuk BEI),
  lalu diambil penuh sekali setelah 16.30;
- net asing diperiksa tiap 3 jam (sumbernya harian);
- Global, Obligasi, dan Berita dimuat ulang sendiri.

Laptop mati atau tidur berarti sinkron berhenti; saat dinyalakan lagi, data langsung dikejar.

Sumber: Yahoo Finance (harga, fundamental), risan/saham-id (daftar emiten, net asing),
widget TradingView (grafik), imbal hasil obligasi dari TradingView (titik akses tidak resmi,
bisa berubah), RSS CNBC Indonesia, Antara, Kontan, IDX Channel (berita), IDX Edge PRO di arjum.com (broker summary, pihak ketiga). Catatan uji sumber ada di `docs/sumber-data.md`.
