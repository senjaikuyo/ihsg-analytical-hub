/* Halaman Grafik: TradingView untuk IHSG atau saham mana pun yang dicari. */
let dipilih = (new URLSearchParams(location.search).get('kode') || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6);
const emiten = () => window.SCREENER?.saham || [];

function tampilkan() {
    const s = emiten().find(x => x.kode === dipilih);
    grafikTradingView($('#grafik'), `IDX:${dipilih || 'COMPOSITE'}`);
    $('#ganti').innerHTML = `<span class="g"><span class="sub">Cari saham</span><span class="hl">${dipilih ? esc(dipilih) + (s ? `, ${esc(s.nama)}` : '') : 'IHSG'}</span></span>${ikon('lanjut')}`;
    $('#panel-ihsg').hidden = Boolean(dipilih);
    $('#panel-saham').hidden = !dipilih;
    if (!dipilih) return;
    const nilai = (nama, v, d = 0) => `<div class="baris"><span class="g hl">${nama}</span><span class="r num hl">${v === null || v === undefined ? '-' : angka(v, d)}</span></div>`;
    $('#panel-saham').innerHTML = (s ? `<div class="sech"><h2 class="t2">Ringkasan ${esc(dipilih)}</h2></div><div class="grup">
        <div class="baris"><span class="g hl">Harga</span><span class="r num"><span class="hl">${angka(s.harga, 0)}</span><span class="foot ${arah(s.persen)}">${bertanda(s.persen)}%</span></span></div>
        ${nilai('RSI 14', s.rsi)}${nilai('SMA 20', s.sma20)}${nilai('SMA 50', s.sma50)}${nilai('Skor BSJP', s.bsjp)}${nilai('Skor Daytrade', s.daytrade)}${nilai('Skor Swing', s.swing)}</div>` : '')
        + `<a class="tombol tekan" style="margin-top:12px" href="saham.html?kode=${esc(dipilih)}">Detail ${esc(dipilih)}</a>`;
}

function cari() {
    bukaLembar('Cari saham', `<input class="cari" id="kata" type="search" placeholder="Kode atau nama, mis. BBCA" aria-label="Cari saham" autocomplete="off"><div class="grup pilihan" id="temuan" style="margin-top:12px"></div>`);
    const isi = () => {
        const q = $('#kata').value.trim().toUpperCase();
        const cocok = emiten().filter(s => !q || s.kode.startsWith(q) || s.nama.toUpperCase().includes(q))
            .sort((a, b) => (q ? b.kode.startsWith(q) - a.kode.startsWith(q) : 0) || b.nilai - a.nilai).slice(0, 30);
        const baris = (kode, nama) => `<button class="baris" data-kode="${esc(kode)}"><span class="g"><span class="hl">${esc(kode || 'IHSG')}</span><span class="sub potong">${esc(nama)}</span></span></button>`;
        /* Kode yang tidak ada di daftar (atau daftar belum diambil) tetap bisa dibuka. */
        const bebas = /^[A-Z0-9]{4,6}$/.test(q) && !cocok.some(s => s.kode === q) ? baris(q, 'Buka kode ini di TradingView') : '';
        $('#temuan').innerHTML = (q ? '' : baris('', 'Indeks Harga Saham Gabungan')) + bebas + cocok.map(s => baris(s.kode, s.nama)).join('')
            || '<div class="baris"><span class="sub">Tidak ada saham yang cocok.</span></div>';
    };
    $('#kata').oninput = isi;
    $('#temuan').onclick = e => {
        const t = e.target.closest('[data-kode]');
        if (!t) return;
        dipilih = t.dataset.kode;
        history.replaceState(null, '', dipilih ? `?kode=${dipilih}` : location.pathname);
        $('#lembar').close();
        tampilkan();
    };
    isi();
    $('#kata').focus();
}
$('#ganti').addEventListener('click', cari);
tampilkan();

Pasar.pantau(data => {
    const { sma, oscillator: o, volatility: v } = data.metrics, harga = data.market_data.price_current;
    const baris = (nama, ket, nilai, tambahan = '') =>
        `<div class="baris"><span class="g"><span class="hl">${nama}</span><span class="sub">${ket}</span></span><span class="r num"><span class="hl">${nilai}</span>${tambahan}</span></div>`;
    $('#sma').innerHTML = [['SMA 5', sma.sma_5], ['SMA 20', sma.sma_20], ['SMA 50', sma.sma_50]].map(([n, s]) =>
        baris(n, harga >= s ? 'Harga di atas rata-rata' : 'Harga di bawah rata-rata', angka(s), `<span class="foot ${arah(harga - s)}">${bertanda((harga / s - 1) * 100)}%</span>`)).join('');
    $('#osilator').innerHTML =
        baris('RSI 14', o.rsi_14 >= 70 ? 'Jenuh beli' : o.rsi_14 <= 30 ? 'Jenuh jual' : 'Netral', angka(o.rsi_14)) +
        baris('Momentum 3 hari', 'Selisih poin', `<span class="${arah(o.momentum_3)}">${bertanda(o.momentum_3)}</span>`) +
        baris('Momentum 10 hari', 'Selisih poin', `<span class="${arah(o.momentum_10)}">${bertanda(o.momentum_10)}</span>`) +
        baris('Rasio volume', 'Dibanding rata-rata 20 hari', v.volume_ratio ? `${angka(v.volume_ratio)}x` : '-') +
        baris('Rentang intraday', 'Tertinggi ke terendah', `${angka(v.intraday_range_pct)}%`);
});
