# Sumber data: hasil uji dari laptop

Diuji 28 Des 2026, sekitar 23.00 WIB, dengan permintaan HTTP biasa.

| Sumber | Dipakai untuk | Hasil |
|---|---|---|
| Yahoo Finance (`query1.finance.yahoo.com`, simbol `.JK`) | harga harian, fundamental | Bisa (HTTP 200) |
| Widget TradingView (`IDX:BBCA`) | grafik di browser | Tampil, data akhir hari |
| `idx.co.id/primary/...` (ringkasan saham, broker, profil emiten) | net asing, daftar emiten | **Diblokir**: HTTP 403, tantangan Cloudflare |
| `indopremier.com` halaman depan | - | HTTP 200 |
| `indopremier.com/module/saham/include/*.php` | broker summary (bandarmologi) | **Gagal**: HTTP 502 di semua percobaan (terakhir 23.19 WIB) |

## Catatan
- Blokir Cloudflare di idx.co.id tidak diakali. Proyek acuan (fzn0x/idx) juga hanya
  mendeteksi blokir itu dan melaporkannya.
- HTTP 502 adalah galat server, jadi bisa jadi sementara. Perlu diuji ulang di jam bursa.
  Sebelum berhasil, fitur bandarmologi belum boleh dianggap jalan.
