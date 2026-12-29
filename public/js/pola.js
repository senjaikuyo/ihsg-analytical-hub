/* Halaman Pola candle. */
(() => {
    /* Candle: [x, atas ekor, atas badan, bawah badan, bawah ekor, naik?]. y makin besar makin bawah. */
    const JENIS = {
        hammer: { nama: 'Hammer', arah: ['naik', 'Tanda bisa berbalik naik'],
            candle: [[14, 6, 10, 30, 34, false], [38, 24, 28, 48, 52, false], [70, 48, 50, 62, 92, true]],
            bentuk: 'Seperti palu: badan kecil di atas, ekor bawah panjang (minimal dua kali badan). Muncul setelah harga turun. Warnanya boleh hijau atau merah.',
            arti: 'Harga sempat dibanting jauh ke bawah, lalu pembeli masuk dan mengangkatnya lagi sebelum tutup.',
            cek: 'Tunggu besoknya tutup di atas harga hammer dengan volume ramai. Kalau tembus ujung ekornya, tanda ini gagal.' },
        'engulfing-naik': { nama: 'Engulfing naik', arah: ['naik', 'Tanda bisa berbalik naik'],
            candle: [[30, 30, 36, 58, 64, false], [62, 18, 24, 70, 76, true]],
            bentuk: 'Dua candle: merah kecil, lalu hijau besar yang badannya menutupi seluruh badan merah kemarin.',
            arti: 'Pembeli hari ini lebih kuat daripada penjual kemarin.',
            cek: 'Lebih bisa dipercaya kalau muncul setelah turun dan volumenya besar. Batas gagalnya di titik terendah candle hijau.' },
        'engulfing-turun': { nama: 'Engulfing turun', arah: ['turun', 'Tanda bisa berbalik turun'],
            candle: [[30, 30, 36, 58, 64, true], [62, 18, 24, 70, 76, false]],
            bentuk: 'Dua candle: hijau kecil, lalu merah besar yang badannya menutupi seluruh badan hijau kemarin.',
            arti: 'Penjual hari ini mengalahkan pembeli kemarin.',
            cek: 'Hati-hati kalau mau beli. Kalau sudah punya, lihat apakah besoknya lanjut turun.' },
        doji: { nama: 'Doji', arah: ['', 'Belum jelas arahnya'],
            candle: [[48, 14, 47, 51, 86, true]],
            bentuk: 'Seperti tanda tambah: harga buka dan tutup hampir sama.',
            arti: 'Pembeli dan penjual seimbang, pasar masih ragu.',
            cek: 'Jangan langsung bertindak. Lihat candle besoknya mau ke atas atau ke bawah.' }
    };
    const gambarCandle = j => `<svg viewBox="0 0 96 100" role="img" aria-label="Gambar ${j.nama}">${j.candle.map(([x, atas, a, b, bawah, naik]) =>
        `<g class="${naik ? 'naik' : 'turun'}"><path d="M${x} ${atas}V${bawah}" stroke="currentColor" stroke-width="2.5"/><rect x="${x - 8}" y="${a}" width="16" height="${b - a}" rx="2" fill="currentColor"/></g>`).join('')}</svg>`;
    let pilih = 'hammer';
    function gambar() {
        const data = window.SCREENER;
        if (!data) { $('#sub').textContent = 'Data screener belum ada. Nyalakan server di laptop.'; return; }
        const ramai = data.saham.filter(s => s.nilai >= 1e9);
        const isi = ramai.filter(s => s.pola?.includes(pilih)).sort((a, b) => b.nilai - a.nilai);
        $('#sub').textContent = `${isi.length} saham, sesi ${tanggalPendek(data.tanggal)}`;
        $('#jenis').innerHTML = Object.entries(JENIS).map(([k, { nama }]) => `<button class="chip tekan" data-pola="${k}" aria-pressed="${k === pilih}">${nama} ${ramai.filter(s => s.pola?.includes(k)).length}</button>`).join('');
        const j = JENIS[pilih];
        $('#arti').innerHTML = `${gambarCandle(j)}<div><span class="label ${j.arah[0]}">${j.arah[1]}</span>
            <p><b>Bentuknya.</b> ${j.bentuk}</p><p><b>Artinya.</b> ${j.arti}</p><p><b>Yang dicek.</b> ${j.cek}</p></div>`;
        $('#hasil').innerHTML = isi.map(s => `<a class="baris" href="saham.html?kode=${s.kode}"><span class="g"><span class="hl">${s.kode}</span><span class="sub potong">${esc(s.nama)}</span></span>
            <span class="r num"><span class="hl">${angka(s.harga, 0)}</span><span class="foot ${arah(s.persen)}">${bertanda(s.persen)}%</span></span></a>`).join('') || '<div class="baris"><span class="sub">Tidak ada saham dengan pola ini.</span></div>';
    }
    $('#jenis').addEventListener('click', e => {
        const t = e.target.closest('[data-pola]');
        if (t) { pilih = t.dataset.pola; gambar(); }
    });
    document.addEventListener('data-baru', gambar);
    gambar();
})();
