/* Ringkasan sore: disusun ulang dari data terbaru setiap halaman dibuka atau selesai sinkron. */
(() => {
    const baris = (kiri, ket, kanan, ke) => `<a class="baris" href="${ke}"><span class="g"><span class="hl">${kiri}</span>${ket ? `<span class="sub">${ket}</span>` : ''}</span><span class="r num hl">${kanan}</span></a>`;
    const kosong = t => `<div class="baris"><span class="sub">${t}</span></div>`;
    const simpanan = k => { try { return JSON.parse(localStorage.getItem(k)) || []; } catch (e) { return []; } };
    const uang = n => `${n < 0 ? '-' : '+'}Rp${angka(Math.abs(n) / 1e9, 0)} M`;

    async function ihsg() {
        try {
            const res = await fetch('/api/v1/market/analysis');
            if (!res.ok) throw new Error();
            const m = (await res.json()).market_data;
            $('#ihsg').innerHTML = `<p class="sub">IHSG</p><p class="besar num">${angka(m.price_current)}</p><p><span class="label num ${arah(m.change_point)}">${bertanda(m.change_point)} (${bertanda(m.change_percentage)}%)</span></p>`;
        } catch (e) { $('#ihsg').innerHTML = '<p class="sub">IHSG belum bisa dimuat.</p>'; }
    }

    async function screener() {
        const sembunyi = simpanan('rumus-sembunyi');
        const daftar = [...RUMUS_BAWAAN.filter(r => !sembunyi.includes(r.id)), ...simpanan('rumus')];
        if (!daftar.length) { $('#screener').innerHTML = kosong('Belum ada rumus.'); return; }
        const hasil = [];
        for (const r of daftar) {
            let isi = 'gagal dihitung', jumlah = '-';
            try {
                const res = await fetch('/api/v1/rumus', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ rumus: r.rumus }) });
                if (res.ok) {
                    const d = await res.json();
                    jumlah = d.cocok.length;
                    isi = d.cocok.slice(0, 8).join(', ') + (d.cocok.length > 8 ? ', dan lainnya' : '') || 'tidak ada';
                }
            } catch (e) { /* tetap tampil sebagai gagal */ }
            hasil.push(baris(esc(r.nama), esc(isi), jumlah, 'screener.html'));
            $('#screener').innerHTML = hasil.join('');
        }
    }

    function lain() {
        const s = window.SCREENER, a = window.ASING;
        $('#sub').textContent = s ? `Sesi ${tanggalPendek(s.tanggal)}${SCREENER.diperbarui ? `, data pukul ${SCREENER.diperbarui.slice(11, 16).replace(':', '.')}` : ''}` : 'Data screener belum ada';
        const sektor = s ? hitungSektor(s.saham).filter(x => x.saham.length >= 5) : [];
        const tampil = sektor.length > 6 ? [...sektor.slice(0, 3), ...sektor.slice(-3)] : sektor;
        $('#sektor').innerHTML = tampil.map((x, i) => baris(esc(x.nama), i < 3 ? 'terkuat' : 'terlemah', `<span class="${arah(x.persen)}">${bertanda(x.persen)}%</span>`, 'sektor.html')).join('') || kosong('Belum ada data.');
        if (a) {
            const net = a.saham.map(x => ({ kode: x.kode, rp: x.net['1'][1] })).sort((x, y) => y.rp - x.rp);
            const total = net.reduce((n, x) => n + x.rp, 0);
            $('#asing').innerHTML = baris('Total asing', `data sampai ${tanggalPendek(a.tanggal)}`, `<span class="${arah(total)}">${uang(total)}</span>`, 'asing.html')
                + baris('Paling dibeli', net.slice(0, 3).map(x => `${x.kode} ${uang(x.rp)}`).join(', '), '', 'asing.html')
                + baris('Paling dijual', net.slice(-3).reverse().map(x => `${x.kode} ${uang(x.rp)}`).join(', '), '', 'asing.html');
        } else $('#asing').innerHTML = kosong('Data asing belum ada.');
        $('#pola').innerHTML = [['hammer', 'Hammer'], ['engulfing-naik', 'Engulfing naik'], ['engulfing-turun', 'Engulfing turun'], ['doji', 'Doji']]
            .map(([k, nama]) => baris(nama, '', s ? s.saham.filter(x => x.nilai >= 1e9 && x.pola?.includes(k)).length : '-', 'pola.html')).join('');
    }

    const semua = () => { lain(); ihsg(); screener(); };
    document.addEventListener('data-baru', semua);
    semua();
})();
