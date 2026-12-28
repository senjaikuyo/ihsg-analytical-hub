/* Halaman Setelan: semua pilihan tersimpan di perangkat ini. */
const PILIHAN = {
    tema: [['sistem', 'Sistem'], ['terang', 'Terang'], ['gelap', 'Gelap']],
    rentang: [['sesi', 'Sesi terakhir'], ['semua', '5 sesi']]
};

function gambar() {
    for (const [kunci, opsi] of Object.entries(PILIHAN)) {
        $(`#${kunci}`).innerHTML = opsi.map(([v, nama]) => `<button data-v="${v}" aria-pressed="${Setelan.nilai[kunci] === v}">${nama}</button>`).join('');
    }
    document.querySelectorAll('.sw').forEach(s => s.setAttribute('aria-checked', Setelan.nilai[s.dataset.k]));
}
$('.halaman').addEventListener('click', e => {
    const sakelar = e.target.closest('.sw'), opsi = e.target.closest('[data-v]');
    if (sakelar) Setelan.ubah(sakelar.dataset.k, !Setelan.nilai[sakelar.dataset.k]);
    else if (opsi) Setelan.ubah(opsi.parentElement.id, opsi.dataset.v);
    else return;
    gambar();
});
gambar();
