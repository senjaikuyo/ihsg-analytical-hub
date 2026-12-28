/* Halaman Berita: judul dan cuplikan dari RSS; isi lengkap dibaca di situs sumbernya. */
let berita = [], sumber = 'Semua';
const waktu = iso => new Date(iso).toLocaleString('id-ID', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });

function gambar() {
    $('#saring').innerHTML = ['Semua', ...new Set(berita.map(b => b.sumber))].map(k => `<button class="chip tekan" aria-pressed="${k === sumber}">${k}</button>`).join('');
    $('#berita').innerHTML = berita.map((b, i) => (sumber !== 'Semua' && b.sumber !== sumber) ? '' :
        `<button class="baris" data-i="${i}"><span class="g"><span class="hl">${esc(b.judul)}</span><span class="sub">${b.sumber}, ${waktu(b.waktu)}</span></span>${ikon('lanjut')}</button>`).join('');
}
$('#saring').addEventListener('click', e => {
    const chip = e.target.closest('.chip');
    if (chip) { sumber = chip.textContent; gambar(); }
});
$('#berita').addEventListener('click', e => {
    const baris = e.target.closest('[data-i]');
    if (!baris) return;
    const b = berita[baris.dataset.i];
    bukaLembar(esc(b.judul), `<p class="sub">${b.sumber}, ${waktu(b.waktu)}</p><p>${esc(b.ringkas)}</p>
        <a class="tombol tekan" href="${esc(b.tautan)}" target="_blank" rel="noopener noreferrer">Baca di ${b.sumber}</a>`);
});
ambilData('/api/v1/berita', '#berita', hasil => { berita = hasil; gambar(); });
