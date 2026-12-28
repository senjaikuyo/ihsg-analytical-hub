/* Halaman Pola candle. */
(() => {
    const JENIS = {
        hammer: ['Hammer', 'Ekor bawah panjang setelah turun. Sering dibaca sebagai tanda pembeli mulai masuk.'],
        'engulfing-naik': ['Engulfing naik', 'Badan hijau menelan badan merah sebelumnya.'],
        'engulfing-turun': ['Engulfing turun', 'Badan merah menelan badan hijau sebelumnya.'],
        doji: ['Doji', 'Buka dan tutup hampir sama. Pasar ragu.']
    };
    let pilih = 'hammer';
    function gambar() {
        const data = window.SCREENER;
        if (!data) { $('#sub').textContent = 'Data screener belum ada. Nyalakan server di laptop.'; return; }
        const ramai = data.saham.filter(s => s.nilai >= 1e9);
        const isi = ramai.filter(s => s.pola?.includes(pilih)).sort((a, b) => b.nilai - a.nilai);
        $('#sub').textContent = `${isi.length} saham, sesi ${tanggalPendek(data.tanggal)}`;
        $('#jenis').innerHTML = Object.entries(JENIS).map(([k, [nama]]) => `<button class="chip tekan" data-pola="${k}" aria-pressed="${k === pilih}">${nama} ${ramai.filter(s => s.pola?.includes(k)).length}</button>`).join('');
        $('#arti').textContent = JENIS[pilih][1];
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
