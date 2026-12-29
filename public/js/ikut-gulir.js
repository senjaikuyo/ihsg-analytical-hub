/* Laptop: kolom yang pendek meluncur turun mengikuti gulir, jadi tidak ada ruang kosong di sebelah kolom yang panjang.
   Kolom pendek bergeser sebanding dengan posisi gulir: di atas halaman keduanya rata atas, di bawah rata bawah. */
(() => {
    const kolom = [...document.querySelectorAll('.halaman.ikut-gulir>.kolom>div')];
    if (kolom.length !== 2) return;
    const laptop = matchMedia('(min-width:1024px)');
    let antre = false;
    function atur() {
        antre = false;
        const [a, b] = kolom.map(k => k.offsetHeight);
        const pendek = kolom[a < b ? 0 : 1], lain = kolom[a < b ? 1 : 0];
        lain.style.transform = '';
        const selisih = Math.abs(a - b), maks = document.documentElement.scrollHeight - innerHeight;
        if (!laptop.matches || maks <= 0) { pendek.style.transform = ''; return; }
        /* Kolom pendek yang lebih rendah dari layar cukup menempel di atas; yang lebih tinggi bergeser sebanding. */
        const tinggi = Math.min(a, b), geser = tinggi < innerHeight ? scrollY : scrollY * selisih / maks;
        pendek.style.transform = `translateY(${Math.round(Math.min(Math.max(geser, 0), selisih))}px)`;
    }
    const minta = () => { if (!antre) { antre = true; requestAnimationFrame(atur); } };
    addEventListener('scroll', minta, { passive: true });
    addEventListener('resize', minta);
    const amati = new ResizeObserver(minta);
    kolom.forEach(k => amati.observe(k));
})();
