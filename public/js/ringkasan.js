/* Ringkasan pasar di halaman Pasar, dari data screener. */
(() => {
    /* Saham sepi (nilai di bawah Rp1 miliar) tidak masuk daftar naik dan turun. */
    const RAMAI = 1e9;
    let pilih = 'naik';
    const DAFTAR = {
        naik: ['Naik', s => s.filter(x => x.nilai >= RAMAI && x.persen > 0).sort((a, b) => b.persen - a.persen)],
        turun: ['Turun', s => s.filter(x => x.nilai >= RAMAI && x.persen < 0).sort((a, b) => a.persen - b.persen)],
        ramai: ['Teramai', s => [...s].sort((a, b) => b.nilai - a.nilai)]
    };

    function gambar() {
        const semua = window.SCREENER?.saham;
        $('#ringkasan').hidden = !semua;
        if (!semua) return;
        const naik = semua.filter(x => x.persen > 0).length, turun = semua.filter(x => x.persen < 0).length;
        const jam = SCREENER.diperbarui ? SCREENER.diperbarui.slice(11, 16).replace(':', '.') : '-';
        $('#lebar').innerHTML = `<div><b class="num naik">${naik}</b><span>Saham naik</span></div><div><b class="num turun">${turun}</b><span>Saham turun</span></div>
            <div><b class="num">${semua.length - naik - turun}</b><span>Tetap</span></div><div><b class="num">${jam}</b><span>Diambil ${tanggalPendek(SCREENER.tanggal)}, tertunda sekitar 10 menit</span></div>`;
        $('#pilih-daftar').innerHTML = Object.entries(DAFTAR).map(([k, [nama]]) => `<button class="chip tekan" data-daftar="${k}" aria-pressed="${k === pilih}">${nama}</button>`).join('');
        $('#teratas').innerHTML = DAFTAR[pilih][1](semua).slice(0, 8).map(s => `<a class="baris" href="saham.html?kode=${s.kode}">
            <span class="g"><span class="hl">${s.kode}</span><span class="sub potong">${esc(s.nama)}</span></span>
            <span class="r num"><span class="hl">${angka(s.harga, 0)}</span><span class="foot ${arah(s.persen)}">${bertanda(s.persen)}%</span></span></a>`).join('');
    }

    $('#pilih-daftar').addEventListener('click', e => {
        const t = e.target.closest('[data-daftar]');
        if (t) { pilih = t.dataset.daftar; gambar(); }
    });
    document.addEventListener('data-baru', gambar);
    gambar();
})();
