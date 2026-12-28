/* Halaman Grafik: rentang sesi dan indikator. */
let rentang = Setelan.nilai.rentang, terakhir = null;

function gambar() {
    if (!terakhir) return;
    const hari = Pasar.sesi(terakhir.chart_data?.intraday || []);
    const titik = rentang === 'sesi'
        ? hari[hari.length - 1]
        : hari.flatMap((h, i) => h.map(t => ({ nilai: t.nilai, label: `H${i + 1} ${t.label}` })));
    document.querySelectorAll('#rentang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.r === rentang));
    if (!titik) { $('#grafik').innerHTML = '<p class="sub">Belum ada data intraday.</p>'; return; }
    grafikGaris($('#grafik'), titik, { acuan: rentang === 'sesi' ? terakhir.market_data.price_close_prev : null, nama: 'Grafik IHSG' });
    $('#ket').textContent = rentang === 'sesi'
        ? 'Interval 5 menit. Garis putus-putus adalah penutupan kemarin.'
        : `Interval 5 menit, ${hari.length} sesi bursa. H${hari.length} adalah sesi terakhir.`;
}

$('#rentang').addEventListener('click', e => {
    const tombol = e.target.closest('button');
    if (tombol) { rentang = tombol.dataset.r; gambar(); }
});

Pasar.pantau(data => {
    terakhir = data;
    gambar();
    const { sma, oscillator: o, volatility: v } = data.metrics, harga = data.market_data.price_current;
    const baris = (nama, ket, nilai, tambahan = '') =>
        `<div class="baris"><span class="g"><span class="hl">${nama}</span><span class="sub">${ket}</span></span><span class="r num"><span class="hl">${nilai}</span>${tambahan}</span></div>`;
    $('#sma').innerHTML = [['SMA 5', sma.sma_5], ['SMA 20', sma.sma_20], ['SMA 50', sma.sma_50]].map(([n, s]) =>
        baris(n, harga >= s ? 'Harga di atas rata-rata' : 'Harga di bawah rata-rata', angka(s), `<span class="foot ${arah(harga - s)}">${bertanda((harga / s - 1) * 100)}%</span>`)).join('');
    $('#osilator').innerHTML =
        baris('RSI 14', o.rsi_14 >= 70 ? 'Jenuh beli' : o.rsi_14 <= 30 ? 'Jenuh jual' : 'Netral', angka(o.rsi_14)) +
        baris('Momentum 3 hari', 'Selisih poin', `<span class="${arah(o.momentum_3)}">${bertanda(o.momentum_3)}</span>`) +
        baris('Momentum 10 hari', 'Selisih poin', `<span class="${arah(o.momentum_10)}">${bertanda(o.momentum_10)}</span>`) +
        baris('Rasio volume', 'Dibanding rata-rata 20 hari', `${angka(v.volume_ratio)}x`) +
        baris('Rentang intraday', 'Tertinggi ke terendah', `${angka(v.intraday_range_pct)}%`);
});
