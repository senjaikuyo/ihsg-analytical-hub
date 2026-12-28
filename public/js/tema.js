/* Dimuat di <head> supaya tema terpasang sebelum halaman digambar. */
const Setelan = (() => {
    const bawaan = { tema: 'sistem', solid: false, otomatis: true, rentang: 'sesi', contoh: false };
    let simpanan = {};
    try { simpanan = JSON.parse(localStorage.getItem('setelan')) || {}; } catch (e) { /* penyimpanan diblokir */ }
    const nilai = Object.assign({}, bawaan, simpanan);
    const gelapSistem = matchMedia('(prefers-color-scheme: dark)');

    function terapkan() {
        const gelap = nilai.tema === 'gelap' || (nilai.tema === 'sistem' && gelapSistem.matches);
        document.documentElement.dataset.tema = gelap ? 'gelap' : 'terang';
        document.documentElement.dataset.solid = nilai.solid ? 'ya' : 'tidak';
    }
    function ubah(kunci, isi) {
        nilai[kunci] = isi;
        try { localStorage.setItem('setelan', JSON.stringify(nilai)); } catch (e) { /* tidak tersimpan */ }
        terapkan();
    }
    gelapSistem.addEventListener('change', terapkan);
    terapkan();
    return { nilai, ubah };
})();
