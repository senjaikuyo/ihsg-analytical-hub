/* Saham yang sedang memberi sinyal strategi unggulan (hasil uji balik terbaik), dari data screener. */
(() => {
    const LIKUID = 5e9;
    function gambar() {
        const semua = window.SCREENER?.saham;
        const atas = window.UJI ? unggulan() : [];
        $('#unggulan').hidden = !semua || !atas.length;
        if (!semua || !atas.length) return;
        const likuid = semua.filter(x => x.nilai >= LIKUID);
        $('#daftar-unggulan').innerHTML = atas.map(k => {
            const h = uji(k), kena = likuid.filter(x => x.sinyal?.includes(k)).sort((a, b) => b.nilai - a.nilai);
            return `<div class="unggul">
                <div class="baris"><span class="g"><span class="hl">${NAMA_STRATEGI[k]}</span>
                    <span class="sub">Peluang untung ${angka(h.menang, 0)}%, lebih baik dari pasar ${angka(h.p_lebih, 0)}%</span></span>
                    <span class="r num"><span class="hl">${kena.length}</span><span class="foot">saham</span></span></div>
                <div class="unggul-saham">${kena.length ? kena.map(x => `<a href="saham.html?kode=${x.kode}"><b>${x.kode}</b><span class="num ${arah(x.persen)}">${bertanda(x.persen)}%</span></a>`).join('')
                    : '<span class="sub">Tidak ada sinyal hari ini.</span>'}</div></div>`;
        }).join('');
    }
    document.addEventListener('data-baru', gambar);
    gambar();
})();
