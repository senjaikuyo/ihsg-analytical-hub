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

## Riset ulang sumber gratis (28 Des 2026, sekitar 23.30 WIB)

| Sumber | Isi | Akun | Hasil uji |
|---|---|---|---|
| [risan/saham-id](https://github.com/risan/saham-id) (CSV publik) | harian per saham termasuk beli/jual asing (lembar), daftar emiten + sektor, dividen, laporan keuangan | tidak perlu | **Bisa.** 991 file harga; contoh 6 saham terisi sampai 23 Des |
| [Index Alpha](https://indexalpha.id) | broker summary per broker + foreign flow | kunci API (gratis 5 permintaan/hari) | Server menjawab 401 (perlu kunci). Data belum diuji |
| [Zapi](https://zapi.ink/api/finance/idx) | broker summary 10 teratas + foreign flow | kunci API (600 poin/bulan) | **Diblokir** Cloudflare (403) saat diuji tanpa kunci |
| IPOT | broker summary 10 teratas | tidak perlu | Masih 502 |
| [faza-human/idx-momentum](https://github.com/faza-human/idx-momentum) | CSV harian dengan beli/jual asing | tidak perlu | File terbaru di `data/daily` 26 Okt, sudah usang |
| [nichsedge/idx-bei](https://github.com/nichsedge/idx-bei) | scraper idx.co.id | - | Tidak dipakai: cara kerjanya mengakali Cloudflare |
| Invezgo, Sectors | API broker summary | berbayar | Tidak diuji |

Catatan saham-id: repo pribadi pihak ketiga yang baru dibuat 20 Des 2026 dan tanpa lisensi,
jadi bisa berhenti kapan saja. Datanya akhir hari.

## Uji 29 Des 2026 (sekitar 00.00 WIB)

| Sumber | Hasil |
|---|---|
| IPOT broker summary | HTTP 502. Pembacanya sudah dibuat dan lolos uji dengan halaman contoh fzn0x/idx |
| TradingView scanner `TVC:ID01Y..ID30Y` | Jalan (tidak resmi). `ID02Y` tidak ada |
| RSS CNBC Indonesia, Antara, Kontan, IDX Channel | Jalan |
| RSS market.bisnis.com | HTTP 403 Cloudflare, tidak dipakai |
| Yahoo setelah tengah malam | Harga tutup hari terakhir `.JK` kosong di data harian; diisi dari data per jam |

## Uji 29 Des 2026, jam bursa (11.29 sampai 11.33 WIB)

| Sumber | Hasil |
|---|---|
| IPOT `data-brokersummary.php` untuk BBCA (28 dan 29 Des, 3 kali tiap tanggal) | **Gagal**: tidak ada jawaban sampai batas waktu 15 detik |
| IPOT halaman yang sama, batas waktu 30 detik | **Gagal**: 0 byte diterima |
| `indopremier.com` halaman depan, saat yang sama | HTTP 200 |

Kali ini bukan HTTP 502 seperti sebelumnya, tetapi permintaan tetap tidak dijawab. Jam bursa tidak
mengubah hasil. Broker summary masih belum tersedia.

## IDX Edge PRO (arjum.com), uji 29 Des 2026 dengan kunci pemilik app

| Uji | Hasil |
|---|---|
| Broker summary BBCA 1, 5, 20 sesi | Jalan, data sampai 28 Des |
| Total lembar semua broker vs volume Yahoo dan risan/saham-id | Sama (100%) |
| Net asing (`flow=F`) vs beli dikurangi jual asing risan/saham-id, 18 sampai 23 Des | Selaras: selisih sekitar 2% atau kurang setelah dikali harga tutup |

Pihak ketiga tanpa keterangan sumber data. Kuota gratis 1.000 per hari; satu tampilan broker memakai 2.

Rata-rata bandar besar (29 Des 2026): rentang sampai 1 tahun dilayani; satu tampilan memakai 1 permintaan.
