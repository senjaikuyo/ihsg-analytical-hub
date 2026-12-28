/* Halaman Pasar (IHSG). */
const volume = v => (v >= 1e9 ? `${angka(v / 1e9)} M` : v >= 1e6 ? `${angka(v / 1e6)} jt` : angka(v, 0));
const STRATEGI = [['bsjp', 'Beli sore, jual pagi (BSJP)'], ['daytrade', 'Daytrade intraday'], ['swing', 'Swing trading']];

Pasar.pantau(data => {
    const m = data.market_data;
    const posisi = Math.max(3, Math.min(97, 50 + m.change_percentage * 20));

    $('#harga').innerHTML = `
        <p class="besar num">${angka(m.price_current)}</p>
        <p><span class="label num ${arah(m.change_point)}">${bertanda(m.change_point)} (${bertanda(m.change_percentage)}%)</span></p>
        <div class="acuan ${m.change_point < 0 ? 'bawah' : ''}" aria-hidden="true">
            <i class="tr"></i><i class="sp" style="left:${Math.min(posisi, 50)}%;width:${Math.abs(posisi - 50)}%"></i><i class="rf"></i><i class="pt" style="left:${posisi}%"></i>
        </div>
        <div class="acuan-ket foot num"><span>${m.change_point < 0 ? 'Di bawah' : 'Di atas'} penutupan kemarin</span><span>Kemarin ${angka(m.price_close_prev)}</span></div>`;

    $('#angka').innerHTML = [['Buka', angka(m.price_open)], ['Tertinggi', angka(m.price_high)], ['Terendah', angka(m.price_low)], ['Volume', volume(m.volume_traded)]]
        .map(([k, v]) => `<div><b class="num">${v}</b><span>${k}</span></div>`).join('');

    const hari = Pasar.sesi(data.chart_data?.intraday || []);
    if (hari.length) grafikGaris($('#grafik'), hari[hari.length - 1], { acuan: m.price_close_prev, nama: 'IHSG sesi terakhir' });
    else $('#grafik').innerHTML = '<p class="sub">Belum ada data intraday.</p>';

    $('#skor').innerHTML = STRATEGI.map(([kunci, nama]) => {
        const s = data.strategy_engine[kunci];
        return `<article class="kartu skor">
            <div class="skor-atas"><h3 class="hl">${nama}</h3><span class="label ${esc(s.label)}">${esc(s.label)}</span></div>
            <p class="skor-angka besar num">${s.score}<small> dari 100</small></p>
            <div class="meter" aria-hidden="true"><i class="${esc(s.label)}" style="width:${s.score}%"></i><b style="left:40%"></b><b style="left:70%"></b></div>
            <p class="sub">${esc(s.insight_msg)}</p>
        </article>`;
    }).join('');
});
