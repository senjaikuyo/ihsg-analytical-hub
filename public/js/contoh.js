/* DATA CONTOH. Bukan harga atau berita sungguhan; dipakai saat API tidak jalan
   dan untuk halaman yang belum punya sumber data (Global, Obligasi, Berita). */
const Contoh = (() => {
    function deret(awal, akhir, jumlah, goyang, benih) {
        let s = benih;
        const acak = () => (s = (s * 16807) % 2147483647) / 2147483647;
        return Array.from({ length: jumlah }, (_, i) => {
            const f = i / (jumlah - 1);
            const riak = i === 0 || i === jumlah - 1 ? 0 : (acak() - 0.5) * goyang + Math.sin(f * 9 + benih) * goyang * 0.7;
            return +(awal + (akhir - awal) * f + riak).toFixed(2);
        });
    }
    const jam = [];
    for (let m = 9 * 60; m <= 15 * 60 + 45; m += 5) {
        if (m < 12 * 60 || m >= 13 * 60 + 30) jam.push(`${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`);
    }
    const sesi = [[7081, 7104], [7110, 7089], [7092, 7138], [7141, 7172.1], [7180.55, 7214.38]];
    const intraday = sesi.flatMap(([a, b], n) => deret(a, b, jam.length, 14, n + 3).map((price, i) => ({ time: jam[i], price })));

    const analisis = {
        meta: { status: 'contoh' },
        market_data: { price_current: 7214.38, price_open: 7180.55, price_high: 7231.02, price_low: 7166.4, price_close_prev: 7172.1, volume_traded: 14820000000, change_point: 42.28, change_percentage: 0.59 },
        metrics: {
            sma: { sma_5: 7144.2, sma_20: 7048.6, sma_50: 7081.3 },
            oscillator: { rsi_14: 67.4, momentum_3: 76.3, momentum_10: 112.7 },
            volatility: { volume_ratio: 0.96, intraday_range_pct: 0.62 }
        },
        strategy_engine: {
            bsjp: { score: 55, label: 'Netral', insight_msg: 'Momentum tertahan, butuh konfirmasi lanjutan.' },
            daytrade: { score: 50, label: 'Netral', insight_msg: 'Gerak terpantau stabil, hindari agresivitas tinggi.' },
            swing: { score: 80, label: 'Kuat', insight_msg: 'Struktur tren sehat, ideal untuk ditunggangi bbrp hari.' }
        },
        chart_data: { intraday }
    };

    const indeks = [
        ['S&P 500', 'Amerika', 6012.45, 0.34], ['Dow Jones', 'Amerika', 43870.2, -0.12], ['Nasdaq', 'Amerika', 19640.85, 0.71],
        ['Nikkei 225', 'Asia', 39480.6, 1.05], ['Hang Seng', 'Asia', 20115.3, -0.82], ['Straits Times', 'Asia', 3791.14, 0.18], ['KOSPI', 'Asia', 2486.77, -0.44],
        ['FTSE 100', 'Eropa', 8266.9, 0.09], ['DAX', 'Eropa', 20311.5, 0.52]
    ].map(([nama, wilayah, nilai, persen], n) => ({ nama, wilayah, nilai, persen, deret: deret(nilai / (1 + persen / 100), nilai, 24, nilai * 0.004, n + 11) }));

    const obligasi = {
        kurva: [['1 th', 6.42], ['3 th', 6.58], ['5 th', 6.74], ['10 th', 7.02], ['15 th', 7.11], ['20 th', 7.16], ['30 th', 7.19]].map(([label, nilai]) => ({ label, nilai })),
        daftar: [['SBN 2 tahun', 'Indonesia', 6.51, -2], ['SBN 5 tahun', 'Indonesia', 6.74, 1], ['SBN 10 tahun', 'Indonesia', 7.02, 3], ['SBN 20 tahun', 'Indonesia', 7.16, 0],
            ['US Treasury 10 tahun', 'Amerika Serikat', 4.38, -4], ['JGB 10 tahun', 'Jepang', 1.09, 1]].map(([nama, negara, yld, bps]) => ({ nama, negara, yld, bps }))
    };

    const berita = [
        ['Pasar', 'IHSG menguat ditopang saham perbankan', '09.40', ['Indeks bergerak naik sejak pembukaan, dengan saham bank besar sebagai penopang utama.', 'Pelaku pasar menunggu rilis data inflasi sebelum menambah posisi.']],
        ['Ekonomi', 'Inflasi bulanan diperkirakan tetap terkendali', '08.15', ['Harga pangan yang lebih stabil membuat perkiraan inflasi berada dalam kisaran sasaran.', 'Angka resmi menjadi perhatian utama pekan ini.']],
        ['Emiten', 'Emiten energi umumkan rencana dividen interim', 'Kemarin', ['Perseroan menyampaikan rencana pembagian dividen interim kepada pemegang saham.', 'Jadwal cum date diumumkan terpisah.']],
        ['Global', 'Bursa Asia bergerak beragam menunggu keputusan suku bunga', 'Kemarin', ['Sebagian bursa Asia menguat, sebagian lain tertekan aksi ambil untung.', 'Arah suku bunga global masih menjadi penentu sentimen.']],
        ['Ekonomi', 'Rupiah stabil terhadap dolar AS', '26 Des', ['Pergerakan rupiah relatif sempit sepanjang sesi.', 'Aliran dana asing ke obligasi ikut menahan tekanan.']]
    ].map(([kategori, judul, waktu, isi]) => ({ kategori, judul, waktu, isi }));

    return { analisis, indeks, obligasi, berita };
})();

const KOTAK_CONTOH = 'Ini data contoh, bukan harga atau berita sungguhan.';
