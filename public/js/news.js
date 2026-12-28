/* Halaman Berita (data contoh). */
const KATEGORI = ['Semua', ...new Set(Contoh.berita.map(b => b.kategori))];
let kategori = 'Semua';

function gambar() {
    $('#saring').innerHTML = KATEGORI.map(k => `<button class="chip tekan" aria-pressed="${k === kategori}">${k}</button>`).join('');
    $('#berita').innerHTML = Contoh.berita.map((b, i) => (kategori !== 'Semua' && b.kategori !== kategori) ? '' :
        `<button class="baris" data-i="${i}"><span class="g"><span class="hl">${esc(b.judul)}</span><span class="sub">${b.kategori}, ${b.waktu}</span></span>${ikon('lanjut')}</button>`).join('');
}
$('#saring').addEventListener('click', e => {
    const chip = e.target.closest('.chip');
    if (chip) { kategori = chip.textContent; gambar(); }
});
$('#berita').addEventListener('click', e => {
    const baris = e.target.closest('[data-i]');
    if (!baris) return;
    const b = Contoh.berita[baris.dataset.i];
    bukaLembar(esc(b.judul), `<p class="sub">${b.kategori}, ${b.waktu}. Berita contoh.</p>${b.isi.map(p => `<p>${esc(p)}</p>`).join('')}`);
});
gambar();
