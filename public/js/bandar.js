/* Bagian bandarmologi di halaman detail saham. */
(() => {
    let hari = '1';
    const el = $('#bandar');
    const rp = n => (n === null ? '-' : Math.abs(n) >= 1e12 ? `Rp${angka(n / 1e12, 1)} T` : Math.abs(n) >= 1e9 ? `Rp${angka(n / 1e9, 1)} M` : `Rp${angka(n / 1e6, 1)} jt`);
    const jumlah = (daftar, kunci) => daftar.reduce((t, x) => t + (x[kunci] || 0), 0);
    /* Rata-rata tertimbang tiga broker teratas: nilai / lembar. */
    const rataBandar = daftar => { const tiga = daftar.slice(0, 3), lot = jumlah(tiga, 'lot'); return lot ? jumlah(tiga, 'nilai') / (lot * 100) : null; };
    const tabel = (judul, daftar, kelas) => `<div class="baris"><span class="g hl">${judul}</span></div>` + (daftar.length ? daftar.map(b =>
        `<div class="baris"><span class="g"><span class="hl ${kelas}">${b.broker}</span><span class="sub">${b.jenis || ''}</span></span>
         <span class="r num"><span class="hl">${rp(b.nilai)}</span><span class="foot">${angka(b.lot, 0)} lot, rata-rata ${b.rata === null ? '-' : angka(b.rata, 0)}</span></span></div>`).join('')
        : '<div class="baris"><span class="sub">Tidak ada data.</span></div>');
    const kotak = (nilai, nama) => `<div><b class="num">${nilai}</b><span>${nama}</span></div>`;

    function kosong(pesan) {
        $('#bandar-ringkas').innerHTML = [['Rata-rata beli bandar'], ['Rata-rata jual bandar'], ['Status'], ['Net asing']].map(([n]) => kotak('-', n)).join('');
        el.innerHTML = `<div class="baris"><span class="g"><span class="hl">Broker summary belum tersedia</span><span class="sub">${esc(pesan)} Dicoba lagi setiap halaman ini dibuka.</span></span></div>`;
    }

    async function muat() {
        el.innerHTML = '<div class="baris"><span class="tulang" style="width:100%"></span></div>';
        const diminta = hari;
        try {
            const res = await fetch(`/api/v1/bandar/${kode}?hari=${hari}`);
            const d = await res.json().catch(() => ({}));
            if (diminta !== hari) return;
            if (!res.ok) throw new Error(d.pesan || 'Server data belum tersambung.');
            const selisih = jumlah(d.pembeli.slice(0, 5), 'nilai') - jumlah(d.penjual.slice(0, 5), 'nilai');
            const rasio = d.total_nilai ? selisih / d.total_nilai : 0;
            const status = rasio > 0.05 ? '<span class="naik">Akumulasi</span>' : rasio < -0.05 ? '<span class="turun">Distribusi</span>' : 'Netral';
            const beli = rataBandar(d.pembeli), jual = rataBandar(d.penjual);
            $('#bandar-ringkas').innerHTML = kotak(beli ? angka(beli, 0) : '-', 'Rata-rata beli bandar') + kotak(jual ? angka(jual, 0) : '-', 'Rata-rata jual bandar')
                + kotak(status, 'Status') + kotak(rp(d.asing_bersih), 'Net asing');
            el.innerHTML = tabel('Pembeli teratas', d.pembeli, 'naik') + tabel('Penjual teratas', d.penjual, 'turun')
                + `<div class="baris"><span class="foot">${d.mulai} sampai ${d.akhir}, sumber IDX Edge PRO (pihak ketiga). Bandar = 3 broker teratas.${d.cakupan ? ` Total lot sumber ini ${d.cakupan}% dari volume Yahoo.` : ''}</span></div>`;
        } catch (e) {
            if (diminta === hari) kosong(e.message === 'Failed to fetch' ? 'Server data belum tersambung.' : e.message);
        }
    }

    $('#bandar-hari').addEventListener('click', e => {
        const t = e.target.closest('[data-hari]');
        if (!t) return;
        hari = t.dataset.hari;
        document.querySelectorAll('#bandar-hari .chip').forEach(c => c.setAttribute('aria-pressed', c === t));
        muat();
    });
    muat();
})();
