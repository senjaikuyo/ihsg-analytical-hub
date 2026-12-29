/* Harga rata-rata broker yang paling banyak menumpuk (atau melepas) barang dalam periode panjang. */
(() => {
    let bulan = '3';
    const el = $('#besar');
    const kotak = (nilai, nama) => `<div><b class="num">${nilai}</b><span>${nama}</span></div>`;
    const harga = n => (n ? angka(n, 0) : '-');
    /* Jarak harga sekarang dari rata-rata. */
    const jarak = (sekarang, rata) => {
        if (!sekarang || !rata) return '-';
        const p = (sekarang / rata - 1) * 100;
        return `<span class="${arah(p)}">${bertanda(p, 1)}%</span>`;
    };
    const tabel = (judul, sisi, kelas, kata, sekarang) => `<div class="baris"><span class="g hl">${judul}</span></div>` + (sisi.broker.length ? sisi.broker.map(b =>
        `<div class="baris"><span class="g"><span class="hl ${kelas}">${esc(b.broker)}</span><span class="sub">${esc((b.jenis || '').replace(/ (SEKURITAS|SECURITIES).*/i, ''))}</span><span class="foot">${kata} ${angka(b.lot_bersih, 0)} lot</span></span>
         <span class="r num"><span class="hl">${harga(b.rata)}</span><span class="foot">kini ${jarak(sekarang, b.rata)}</span></span></div>`).join('')
        : '<div class="baris"><span class="sub">Tidak ada data.</span></div>');

    async function muat() {
        el.innerHTML = '<div class="baris"><span class="tulang" style="width:100%"></span></div>';
        $('#besar-ringkas').hidden = true;
        const diminta = bulan;
        try {
            const res = await fetch(`/api/v1/bandar-besar/${kode}?bulan=${bulan}`);
            const d = await res.json().catch(() => ({}));
            if (diminta !== bulan) return;
            if (!res.ok) throw new Error(d.pesan || 'Server data belum tersambung.');
            const beli = d.akumulasi, jual = d.distribusi;
            $('#besar-ringkas').hidden = false;
            $('#besar-ringkas').innerHTML = kotak(harga(beli.rata), 'Rata-rata beli 3 penumpuk terbesar') + kotak(jarak(d.harga, beli.rata), `Harga kini ${harga(d.harga)}`)
                + kotak(harga(jual.rata), 'Rata-rata jual 3 pelepas terbesar') + kotak(beli.porsi === null ? '-' : `${angka(beli.porsi, 1)}%`, 'Porsi beli bersih dari volume');
            el.innerHTML = tabel('Penumpuk terbesar', beli, 'naik', 'bersih beli', d.harga) + tabel('Pelepas terbesar', jual, 'turun', 'bersih jual', d.harga)
                + `<div class="baris"><span class="foot">${esc(d.mulai)} sampai ${esc(d.akhir)}, sumber IDX Edge PRO (pihak ketiga).${d.cakupan ? ` Total lot sumber ini ${d.cakupan}% dari volume Yahoo.` : ''} Satu kode broker bisa berisi banyak nasabah, jadi belum tentu satu bandar. Rata-rata belum disesuaikan bila ada stock split atau rights issue.</span></div>`;
        } catch (e) {
            if (diminta !== bulan) return;
            el.innerHTML = `<div class="baris"><span class="g"><span class="hl">Belum tersedia</span><span class="sub">${esc(e.message === 'Failed to fetch' ? 'Server data belum tersambung.' : e.message)}</span></span></div>`;
        }
    }

    $('#besar-bulan').addEventListener('click', e => {
        const t = e.target.closest('[data-bulan]');
        if (!t) return;
        bulan = t.dataset.bulan;
        document.querySelectorAll('#besar-bulan button').forEach(c => c.setAttribute('aria-pressed', c === t));
        muat();
    });
    muat();
})();
