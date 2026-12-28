/* Ukuran posisi dari modal dan batas rugi. */
(() => {
    const form = $('#hitung');
    const fraksi = h => (h < 200 ? 1 : h < 500 ? 2 : h < 2000 ? 5 : h < 5000 ? 10 : 25);
    const bawah = h => Math.floor(h / fraksi(h) + 1e-9) * fraksi(h);
    const atas = h => Math.ceil(h / fraksi(h) - 1e-9) * fraksi(h);
    const rp = n => `Rp${angka(n, 0)}`;
    const baris = (nama, nilai) => `<div class="baris" style="padding-left:0;padding-right:0"><span class="g">${nama}</span><span class="r num hl">${nilai}</span></div>`;

    function hitung() {
        const f = new FormData(form), [modal, risiko, beli, persen] = ['modal', 'risiko', 'beli', 'stop'].map(k => Number(f.get(k)));
        if (!(modal > 0 && risiko > 0 && beli > 0 && persen > 0)) { $('#hasil').innerHTML = '<p class="sub">Isi modal dan harga beli.</p>'; return; }
        const stop = bawah(beli * (1 - persen / 100));
        if (stop < 1 || stop >= beli) { $('#hasil').innerHTML = '<p class="sub">Stop loss harus di bawah harga beli dan minimal Rp1.</p>'; return; }
        const rugiLembar = beli - stop + beli * 0.0015 + stop * 0.0025;
        const dariRisiko = Math.floor(modal * risiko / 100 / (rugiLembar * 100));
        const dariModal = Math.floor(modal / (beli * 100 * 1.0015));
        const lot = Math.min(dariRisiko, dariModal);
        const target = atas(beli + 2 * (beli - stop));
        $('#hasil').innerHTML = `<p class="sub">Beli paling banyak</p><p class="besar num">${angka(lot, 0)} lot</p>
            ${lot === 0 ? '<p class="foot turun">Modal atau batas rugi terlalu kecil untuk 1 lot.</p>' : dariModal < dariRisiko ? '<p class="foot">Dibatasi oleh modal, bukan batas rugi.</p>' : ''}
            ${baris('Harga stop loss', angka(stop, 0))}${baris('Target untung 2x risiko', angka(target, 0))}
            ${baris('Nilai pembelian', rp(lot * 100 * beli))}${baris('Rugi bila kena stop', `<span class="turun">${rp(lot * 100 * rugiLembar)}</span>`)}`;
    }

    const simpanan = (() => { try { return JSON.parse(localStorage.getItem('kalkulator')) || {}; } catch (e) { return {}; } })();
    for (const k of ['modal', 'risiko', 'stop']) if (simpanan[k]) form[k].value = simpanan[k];
    const isiHarga = () => {
        const s = window.SCREENER?.saham.find(x => x.kode === form.kode.value.trim().toUpperCase());
        if (s) form.beli.value = s.harga;
    };
    form.kode.value = (new URLSearchParams(location.search).get('kode') || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6);
    isiHarga();
    form.addEventListener('input', e => {
        if (e.target.name === 'kode') isiHarga();
        try { localStorage.setItem('kalkulator', JSON.stringify({ modal: form.modal.value, risiko: form.risiko.value, stop: form.stop.value })); } catch (x) { /* diblokir */ }
        hitung();
    });
    form.addEventListener('submit', e => e.preventDefault());
    hitung();
})();
