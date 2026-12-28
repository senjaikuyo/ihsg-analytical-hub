/* Halaman Global: indeks dunia dari Yahoo Finance. */
const WILAYAH = ['Semua', 'Asia', 'Amerika', 'Eropa'];
let wilayah = 'Semua', data = [];

function gambar() {
    $('#saring').innerHTML = WILAYAH.map(w => `<button class="chip tekan" aria-pressed="${w === wilayah}">${w}</button>`).join('');
    $('#indeks').innerHTML = data.filter(i => wilayah === 'Semua' || i.wilayah === wilayah).map(i =>
        `<div class="baris"><span class="g"><span class="hl">${esc(i.nama)}</span><span class="sub">${i.wilayah}, ${tanggalPendek(i.tanggal)}</span></span>${sparkline(i.deret)}
         <span class="r num" style="min-width:92px"><span class="hl">${angka(i.nilai)}</span><span class="foot ${arah(i.persen)}">${bertanda(i.persen)}%</span></span></div>`).join('');
}
$('#saring').addEventListener('click', e => {
    const chip = e.target.closest('.chip');
    if (chip) { wilayah = chip.textContent; gambar(); }
});
ambilData('/api/v1/global', '#indeks', hasil => { data = hasil; gambar(); });
