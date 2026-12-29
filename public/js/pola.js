/* Halaman Pola candle: gambar, penjelasan, hasil uji balik di BEI, dan saham yang membentuknya hari ini. */
(() => {
    /* Candle: [x, ujung atas, atas badan, bawah badan, ujung bawah, hijau?]. y makin besar makin bawah. */
    const JENIS = {
        hammer: { arah: 1, candle: [[14, 6, 10, 30, 34, 0], [38, 24, 28, 48, 52, 0], [70, 48, 50, 62, 92, 1]],
            bentuk: 'Seperti palu: badan kecil di atas, ekor bawah panjang (minimal dua kali badan). Muncul setelah harga turun.',
            arti: 'Harga sempat dibanting ke bawah, lalu pembeli mengangkatnya lagi sebelum tutup.' },
        inverted_hammer: { arah: 1, candle: [[14, 6, 10, 30, 34, 0], [38, 24, 28, 48, 52, 0], [70, 30, 72, 82, 84, 1]],
            bentuk: 'Palu terbalik: badan kecil di bawah, ekor atas panjang. Muncul setelah harga turun.',
            arti: 'Pembeli mencoba mendorong naik, tapi belum kuat bertahan sampai tutup.' },
        dragonfly: { arah: 1, candle: [[14, 6, 10, 30, 34, 0], [38, 24, 28, 48, 52, 0], [70, 48, 48, 51, 92, 1]],
            bentuk: 'Doji berbentuk huruf T: buka dan tutup di dekat harga tertinggi, ekor bawah panjang. Muncul setelah turun.',
            arti: 'Penjual sempat menekan jauh, tapi harga kembali ke atas.' },
        engulfing_naik: { arah: 1, candle: [[30, 30, 36, 58, 64, 0], [62, 18, 24, 70, 76, 1]],
            bentuk: 'Merah kecil, lalu hijau besar yang badannya menutupi seluruh badan merah kemarin.',
            arti: 'Pembeli hari ini lebih kuat daripada penjual kemarin.' },
        piercing: { arah: 1, candle: [[30, 20, 24, 62, 66, 0], [62, 36, 40, 72, 76, 1]],
            bentuk: 'Merah panjang, lalu hijau yang buka lebih rendah tapi tutup di atas separuh badan merah.',
            arti: 'Penurunan kemarin dilawan separuh lebih oleh pembeli.' },
        harami_naik: { arah: 1, candle: [[30, 14, 18, 74, 80, 0], [62, 36, 40, 56, 60, 1]],
            bentuk: 'Merah panjang, lalu hijau kecil yang badannya berada di dalam badan merah.',
            arti: 'Tekanan jual mulai berhenti.' },
        morning_star: { arah: 1, candle: [[16, 14, 18, 56, 60, 0], [48, 62, 66, 72, 78, 1], [80, 26, 30, 64, 68, 1]],
            bentuk: 'Tiga candle: merah panjang, candle kecil di bawahnya, lalu hijau yang tutup di atas separuh badan merah pertama.',
            arti: 'Turun, ragu, lalu pembeli mengambil alih.' },
        tiga_prajurit: { arah: 1, candle: [[20, 60, 64, 84, 88, 1], [48, 40, 44, 68, 72, 1], [76, 20, 22, 50, 54, 1]],
            bentuk: 'Tiga hijau berturut-turut, tiap hari tutup lebih tinggi dan dekat harga tertinggi.',
            arti: 'Pembeli menguasai tiga hari berturut-turut.' },
        tiga_garis: { arah: 1, candle: [[12, 10, 14, 34, 38, 0], [34, 26, 30, 50, 54, 0], [56, 42, 46, 66, 70, 0], [82, 8, 12, 70, 74, 1]],
            bentuk: 'Tiga merah turun berturut-turut, lalu satu hijau besar yang menutup semuanya.',
            arti: 'Penurunan tiga hari dihapus dalam sehari.' },
        tweezer_bawah: { arah: 1, candle: [[30, 20, 24, 64, 80, 0], [62, 30, 36, 70, 80, 1]],
            bentuk: 'Dua candle dengan harga terendah yang hampir sama: merah lalu hijau. Muncul setelah turun.',
            arti: 'Harga dua kali ditahan di titik yang sama.' },
        marubozu_naik: { arah: 1, candle: [[48, 14, 14, 86, 86, 1]],
            bentuk: 'Hijau panjang tanpa ekor: buka di harga terendah, tutup di harga tertinggi.',
            arti: 'Pembeli menguasai seharian penuh.' },
        doji: { arah: 0, candle: [[48, 14, 47, 51, 86, 1]],
            bentuk: 'Seperti tanda tambah: harga buka dan tutup hampir sama.',
            arti: 'Pembeli dan penjual seimbang, pasar ragu.' },
        hanging_man: { arah: -1, candle: [[14, 62, 66, 86, 90, 1], [38, 40, 44, 64, 68, 1], [70, 16, 18, 30, 60, 0]],
            bentuk: 'Bentuknya sama dengan hammer, tapi muncul setelah harga naik.',
            arti: 'Penjual mulai berani menekan di puncak.' },
        shooting_star: { arah: -1, candle: [[14, 62, 66, 86, 90, 1], [38, 40, 44, 64, 68, 1], [70, 10, 42, 50, 52, 0]],
            bentuk: 'Badan kecil di bawah, ekor atas panjang. Muncul setelah harga naik.',
            arti: 'Harga sempat melonjak lalu dijual kembali.' },
        engulfing_turun: { arah: -1, candle: [[30, 30, 36, 58, 64, 1], [62, 18, 24, 70, 76, 0]],
            bentuk: 'Hijau kecil, lalu merah besar yang badannya menutupi seluruh badan hijau kemarin.',
            arti: 'Penjual hari ini mengalahkan pembeli kemarin.' },
        dark_cloud: { arah: -1, candle: [[30, 34, 38, 76, 80, 1], [62, 20, 24, 60, 64, 0]],
            bentuk: 'Hijau panjang, lalu merah yang buka lebih tinggi tapi tutup di bawah separuh badan hijau.',
            arti: 'Kenaikan kemarin dilawan separuh lebih oleh penjual.' },
        harami_turun: { arah: -1, candle: [[30, 14, 18, 74, 80, 1], [62, 36, 40, 56, 60, 0]],
            bentuk: 'Hijau panjang, lalu merah kecil yang badannya berada di dalam badan hijau.',
            arti: 'Dorongan beli mulai berhenti.' },
        evening_star: { arah: -1, candle: [[16, 40, 44, 82, 86, 1], [48, 22, 28, 34, 38, 0], [80, 34, 38, 70, 74, 0]],
            bentuk: 'Tiga candle: hijau panjang, candle kecil di atasnya, lalu merah yang tutup di bawah separuh badan hijau pertama.',
            arti: 'Naik, ragu, lalu penjual mengambil alih.' },
        tiga_gagak: { arah: -1, candle: [[20, 12, 16, 40, 44, 0], [48, 32, 36, 60, 64, 0], [76, 50, 54, 80, 84, 0]],
            bentuk: 'Tiga merah berturut-turut, tiap hari tutup lebih rendah dan dekat harga terendah.',
            arti: 'Penjual menguasai tiga hari berturut-turut.' }
    };
    const KELOMPOK = [[1, 'Tanda naik'], [-1, 'Tanda turun'], [0, 'Netral']];
    const ARAH = { 1: ['naik', 'Tanda bisa berbalik naik'], '-1': ['turun', 'Tanda bisa berbalik turun'], 0: ['', 'Belum jelas arahnya'] };
    const gambarCandle = (k, j) => `<svg viewBox="0 0 96 100" role="img" aria-label="Gambar ${NAMA_POLA[k]}">${j.candle.map(([x, atas, a, b, bawah, naik]) =>
        `<g class="${naik ? 'naik' : 'turun'}"><path d="M${x} ${atas}V${bawah}" stroke="currentColor" stroke-width="2.5"/><rect x="${x - 8}" y="${a}" width="16" height="${Math.max(b - a, 2)}" rx="2" fill="currentColor"/></g>`).join('')}</svg>`;
    let pilih = 'hammer';

    function gambar() {
        const data = window.SCREENER;
        if (!data) { $('#sub').textContent = 'Data screener belum ada. Nyalakan server di laptop.'; return; }
        const ramai = data.saham.filter(s => s.nilai >= 1e9);
        const jumlah = k => ramai.filter(s => s.pola?.includes(k)).length;
        const isi = ramai.filter(s => s.pola?.includes(pilih)).sort((a, b) => b.nilai - a.nilai);
        $('#sub').textContent = `${isi.length} saham membentuk ${NAMA_POLA[pilih]}, sesi ${tanggalPendek(data.tanggal)}`;
        $('#jenis').innerHTML = KELOMPOK.map(([a, judul]) => `<p class="foot pola-kelompok">${judul}</p><div class="chips">${Object.keys(JENIS).filter(k => JENIS[k].arah === a)
            .map(k => `<button class="chip tekan" data-pola="${k}" aria-pressed="${k === pilih}">${NAMA_POLA[k]} ${jumlah(k)}</button>`).join('')}</div>`).join('');
        const j = JENIS[pilih], [kelas, teks] = ARAH[j.arah];
        $('#arti').innerHTML = `${gambarCandle(pilih, j)}<div><span class="label ${kelas}">${teks}</span>
            <p><b>Bentuknya.</b> ${j.bentuk}</p><p><b>Artinya menurut teori.</b> ${j.arti}</p>
            <p><b>Hasil uji di BEI.</b> Beli pembukaan besok, jual penutupan hari ke-5, di saham likuid${uji('acak5') ? `, ${Object.keys(uji('acak5').tahun)[0]} sampai ${Object.keys(uji('acak5').tahun).at(-1)}` : ''}.</p>
            ${ringkasUji(uji(`pola_${pilih}`) || uji(pilih), j.arah || 1)}</div>`;
        $('#hasil').innerHTML = isi.map(s => `<a class="baris" href="saham.html?kode=${s.kode}"><span class="g"><span class="hl">${s.kode}</span><span class="sub potong">${esc(s.nama)}</span></span>
            <span class="r num"><span class="hl">${angka(s.harga, 0)}</span><span class="foot ${arah(s.persen)}">${bertanda(s.persen)}%</span></span></a>`).join('') || '<div class="baris"><span class="sub">Tidak ada saham dengan pola ini hari ini.</span></div>';
    }
    $('#jenis').addEventListener('click', e => {
        const t = e.target.closest('[data-pola]');
        if (t) { pilih = t.dataset.pola; gambar(); }
    });
    document.addEventListener('data-baru', gambar);
    gambar();
})();
