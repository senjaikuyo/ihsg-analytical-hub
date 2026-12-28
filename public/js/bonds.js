/* Halaman Obligasi: imbal hasil surat utang dari TradingView. */
const bps = n => (n === 0 ? 'Tetap' : `${n > 0 ? 'Naik' : 'Turun'} ${angka(Math.abs(n), 1)} bps`);

ambilData('/api/v1/obligasi', '#daftar', d => {
    const utama = d.sbn.find(o => o.tenor === 10) || d.sbn[0];
    $('#utama').innerHTML = `<p class="sub">Imbal hasil ${utama.nama}</p><p class="besar num">${angka(utama.yld)}%</p><p class="sub">${bps(utama.bps)} dari sesi sebelumnya</p>`;
    grafikGaris($('#grafik'), d.sbn.map(o => ({ label: `${o.tenor} th`, nilai: o.yld })), { nama: 'Kurva imbal hasil SBN' });
    $('#daftar').innerHTML = [...d.sbn, ...d.pembanding].map(o =>
        `<div class="baris"><span class="g"><span class="hl">${esc(o.nama)}</span><span class="sub">${esc(o.negara)}</span></span>
         <span class="r num"><span class="hl">${angka(o.yld)}%</span><span class="foot">${bps(o.bps)}</span></span></div>`).join('');
});
