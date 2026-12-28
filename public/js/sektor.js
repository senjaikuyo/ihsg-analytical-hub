/* Halaman Sektor: kotak warna per sektor dan per saham. */
(() => {
    let dipilih = null;
    function gambar() {
        const data = window.SCREENER;
        if (!data) { $('#sub').textContent = 'Data screener belum ada. Nyalakan server di laptop.'; return; }
        const sektor = hitungSektor(data.saham);
        $('#sub').textContent = `Sesi ${tanggalPendek(data.tanggal)}`;
        $('#peta').innerHTML = sektor.map(x => `<button class="ubin tekan" data-sektor="${esc(x.nama)}" aria-pressed="${x.nama === dipilih}" style="background:${warnaUbin(x.persen)}">
            <span class="hl">${esc(x.nama)}</span><span class="num">${bertanda(x.persen)}%</span><span class="foot num">${x.naik} naik, ${x.turun} turun</span></button>`).join('');
        const x = sektor.find(s => s.nama === dipilih);
        $('#isi').hidden = !x;
        if (!x) return;
        $('#nama-sektor').textContent = x.nama;
        $('#saham').innerHTML = [...x.saham].sort((a, b) => b.nilai - a.nilai).slice(0, 45).map(s => `<a class="ubin tekan" href="saham.html?kode=${s.kode}" style="background:${warnaUbin(s.persen)}">
            <span class="hl">${s.kode}</span><span class="num">${bertanda(s.persen)}%</span></a>`).join('');
    }
    $('#peta').addEventListener('click', e => {
        const t = e.target.closest('[data-sektor]');
        if (!t) return;
        dipilih = t.dataset.sektor;
        gambar();
        $('#isi').scrollIntoView({ behavior: 'smooth' });
    });
    document.addEventListener('data-baru', gambar);
    gambar();
})();
