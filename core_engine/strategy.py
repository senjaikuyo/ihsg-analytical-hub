"""Skor BSJP, daytrade, dan swing (0 sampai 100) beserta alasannya.

Tiap skor adalah jumlah poin dari beberapa syarat. Ambangnya disusun dari praktik yang umum
(likuiditas, volume, posisi tutup, tren). Hasil uji baliknya di docs/uji-balik.md dan docs/uji-strategi.md.
"""
import pandas as pd

MILIAR = 1e9


def rp(x):
    return f"Rp{x / MILIAR:,.1f} M".replace(",", "_").replace(".", ",").replace("_", ".")


def persen(x):
    return f"{x:+.1f}%".replace(".", ",")


def kali(x):
    return f"{x:.1f}x".replace(".", ",")


def tangga(nilai, anak):
    """Poin dari syarat pertama yang terpenuhi: [(batas_bawah, poin), ...]."""
    return next((poin for batas, poin in anak if nilai >= batas), 0)


def ukur(df):
    """Angka-angka yang dipakai ketiga skor, dari data harian."""
    tutup, tinggi, rendah, volume = df["Close"], df["High"], df["Low"], df["Volume"].fillna(0)
    a = df.iloc[-1]
    sma5, sma20, sma50 = (tutup.rolling(n).mean() for n in (5, 20, 50))
    delta = tutup.diff()
    naik, turun = delta.clip(lower=0).rolling(14).mean(), (-delta.clip(upper=0)).rolling(14).mean()
    jarak = pd.concat([tinggi - rendah, (tinggi - tutup.shift()).abs(), (rendah - tutup.shift()).abs()], axis=1).max(axis=1)
    rata_volume = volume.iloc[-21:-1].mean()
    rentang = a["High"] - a["Low"]
    return {
        "tutup": a["Close"], "buka": a["Open"],
        "posisi": (a["Close"] - a["Low"]) / rentang if rentang > 0 else 0.5,
        "ubah": (a["Close"] / tutup.iloc[-2] - 1) * 100,
        "rsi": float((100 - 100 / (1 + naik / turun)).iloc[-1]),
        "sma5": sma5.iloc[-1], "sma20": sma20.iloc[-1], "sma50": sma50.iloc[-1], "sma20_lalu": sma20.iloc[-6],
        "jauh": (a["Close"] / sma20.iloc[-1] - 1) * 100,
        "bulan": (a["Close"] / tutup.iloc[-21] - 1) * 100,
        "atr": float(jarak.rolling(14).mean().iloc[-1] / a["Close"] * 100),
        "rv": volume.iloc[-1] / rata_volume if rata_volume > 0 and volume.iloc[-1] > 0 else None,
        "nilai": volume.iloc[-1] * a["Close"],
        "nilai_rata": (volume * tutup).iloc[-20:].mean(),
    }


def hasil(poin, batas, kuat, netral, lemah):
    """poin: [(didapat, maksimal, penjelasan)]. batas: (skor_maks, alasan) bila kurang likuid."""
    maks = sum(m for _, m, _ in poin)
    skor = round(sum(p for p, _, _ in poin) / maks * 100) if maks else 0
    alasan = [{"poin": p, "maks": m, "teks": t} for p, m, t in poin]
    if batas and skor > batas[0]:
        skor = batas[0]
        alasan.insert(0, {"poin": None, "maks": None, "teks": batas[1]})
    label, warna, pesan = (("Kuat", "green", kuat) if skor >= 70 else
                           ("Netral", "yellow", netral) if skor >= 40 else ("Lemah", "red", lemah))
    return {"score": skor, "label": label, "color": warna, "insight_msg": pesan, "alasan": alasan}


def eval_bsjp(u, indeks):
    p = [(tangga(u["posisi"], [(0.8, 25), (0.6, 15), (0.4, 5)]), 25,
          f"Tutup di {u['posisi'] * 100:.0f}% rentang hari ini (makin dekat harga tertinggi makin baik)")]
    if u["rv"] is not None and not indeks:
        p.append((tangga(u["rv"], [(2, 25), (1.5, 20), (1, 10)]), 25, f"Volume {kali(u['rv'])} rata-rata 20 hari"))
    ubah = u["ubah"]
    p.append((20 if 1 <= ubah <= 7 else 10 if 0 < ubah < 1 else 8 if 7 < ubah <= 15 else 0, 20,
              f"Harga hari ini {persen(ubah)} (ideal naik 1% sampai 7%)"))
    p.append((10 if u["tutup"] > u["sma5"] else 0, 10, "Di atas rata-rata 5 hari" if u["tutup"] > u["sma5"] else "Di bawah rata-rata 5 hari"))
    p.append((5 if u["tutup"] > u["sma20"] else 0, 5, "Di atas rata-rata 20 hari" if u["tutup"] > u["sma20"] else "Di bawah rata-rata 20 hari"))
    p.append((15 if 50 <= u["rsi"] <= 70 else 7 if 40 <= u["rsi"] <= 80 else 0, 15, f"RSI {u['rsi']:.0f} (ideal 50 sampai 70)"))
    batas = None if indeks or u["nilai"] >= 5 * MILIAR else (40, f"Nilai transaksi {rp(u['nilai'])}, di bawah Rp5 M: susah dijual pagi, skor dibatasi 40")
    return hasil(p, batas, "Ditutup kuat dengan dukungan beli. Tetap siapkan batas rugi untuk pagi hari.",
                 "Sebagian syarat terpenuhi. Tunggu konfirmasi menjelang penutupan.", "Belum layak dibeli sore ini.")


def eval_daytrade(u, indeks):
    p = []
    if not indeks:
        p.append((tangga(u["nilai"], [(50 * MILIAR, 30), (20 * MILIAR, 22), (5 * MILIAR, 12)]), 30, f"Nilai transaksi {rp(u['nilai'])}"))
    atr = u["atr"]
    if indeks:
        poin_atr = tangga(atr, [(1, 25), (0.7, 15), (0.5, 7)])
    else:
        poin_atr = 25 if 3 <= atr <= 8 else 15 if 2 <= atr <= 12 else 7 if atr >= 1 else 0
    p.append((poin_atr, 25, f"Gerak harian rata-rata {atr:.1f}% (ruang untuk ambil untung)".replace(".", ",")))
    if u["rv"] is not None and not indeks:
        p.append((tangga(u["rv"], [(1.5, 20), (1, 12), (0.7, 5)]), 20, f"Volume {kali(u['rv'])} rata-rata 20 hari"))
    p.append((10 if u["tutup"] > u["sma5"] else 0, 10, "Di atas rata-rata 5 hari" if u["tutup"] > u["sma5"] else "Di bawah rata-rata 5 hari"))
    p.append((10 if u["posisi"] >= 0.6 else 0, 10, f"Tutup di {u['posisi'] * 100:.0f}% rentang hari ini"))
    p.append((5 if u["ubah"] > 0 else 0, 5, f"Harga hari ini {persen(u['ubah'])}"))
    batas = None if indeks or u["nilai"] >= MILIAR else (30, f"Nilai transaksi {rp(u['nilai'])}, di bawah Rp1 M: terlalu sepi, skor dibatasi 30")
    return hasil(p, batas, "Ramai dan geraknya lebar. Cocok dipantau untuk transaksi harian.",
                 "Bisa dipantau, tetapi belum istimewa.", "Sepi atau geraknya sempit.")


def eval_swing(u, indeks):
    atas20, urut, menanjak = u["tutup"] > u["sma20"], u["sma20"] > u["sma50"], u["sma20"] > u["sma20_lalu"]
    jauh = u["jauh"]
    p = [(15 if atas20 else 0, 15, "Di atas rata-rata 20 hari" if atas20 else "Di bawah rata-rata 20 hari"),
         (20 if urut else 0, 20, "Rata-rata 20 hari di atas 50 hari" if urut else "Rata-rata 20 hari di bawah 50 hari (tren belum naik)"),
         (10 if menanjak else 0, 10, "Rata-rata 20 hari menanjak" if menanjak else "Rata-rata 20 hari menurun"),
         (15 if 45 <= u["rsi"] <= 65 else 7 if 40 <= u["rsi"] <= 75 else 0, 15, f"RSI {u['rsi']:.0f} (ideal 45 sampai 65)"),
         (20 if 0 <= jauh <= 5 else 10 if 5 < jauh <= 10 else 8 if -3 <= jauh < 0 else 0, 20,
          f"Jarak dari rata-rata 20 hari {persen(jauh)} (ideal 0% sampai 5%, belum terlalu tinggi)"),
         (10 if u["bulan"] > 0 else 0, 10, f"Sebulan terakhir {persen(u['bulan'])}")]
    if u["rv"] is not None and not indeks:
        p.append((10 if u["rv"] >= 1 else 0, 10, f"Volume {kali(u['rv'])} rata-rata 20 hari"))
    batas = None if indeks or u["nilai_rata"] >= 2 * MILIAR else (40, f"Rata-rata transaksi {rp(u['nilai_rata'])} per hari, di bawah Rp2 M: skor dibatasi 40")
    return hasil(p, batas, "Tren naik dan harga belum terlalu jauh. Batas rugi di bawah rata-rata 20 hari.",
                 "Tren belum jelas. Tunggu harga kembali di atas rata-rata 20 hari.", "Tren sedang turun.")


def analyze_strategy(df, indeks=False):
    """Skor dari data harian. indeks=True untuk IHSG: syarat volume dan rupiah dilewati."""
    u = ukur(df)
    return {"bsjp": eval_bsjp(u, indeks), "daytrade": eval_daytrade(u, indeks), "swing": eval_swing(u, indeks)}
