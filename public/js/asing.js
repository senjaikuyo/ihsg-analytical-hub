/* Halaman Asing: saham yang paling banyak dibeli dan dijual investor asing. */
const BANYAK = 20;
let rentang = '1';

const rupiah = n => {
    const a = Math.abs(n), tanda = n > 0 ? '+' : n < 0 ? '-' : '';
    const [bagi, satuan] = a >= 1e12 ? [1e12, ' T'] : a >= 1e9 ? [1e9, ' M'] : a >= 1e6 ? [1e6, ' jt'] : [1, ''];
    return `${tanda}Rp${angka(a / bagi, satuan ? 1 : 0)}${satuan}`;
};

const baris = s => {
    const [lembar, nilai] = s.net[rentang];
    return `<div class="baris"><span class="g"><span class="hl">${esc(s.kode)}</span><span class="sub potong">${esc(s.nama)}</span>
        <span class="foot num">${angka(s.harga, 0)} <span class="${arah(s.persen)}">${bertanda(s.persen)}%</span></span></span>
        <span class="r num"><span class="hl ${arah(nilai)}">${rupiah(nilai)}</span><span class="foot">${bertanda(lembar / 100, 0)} lot</span></span></div>`;
};

function gambar() {
    const cari = $('#cari').value.trim().toUpperCase();
    document.querySelectorAll('#rentang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.r === rentang));
    const urut = [...window.ASING.saham].sort((a, b) => b.net[rentang][1] - a.net[rentang][1]);
    const daftar = cari
        ? [['Hasil pencarian', urut.filter(s => s.kode.includes(cari) || s.nama.toUpperCase().includes(cari)).slice(0, BANYAK)]]
        : [['Paling banyak dibeli asing', urut.filter(s => s.net[rentang][1] > 0).slice(0, BANYAK)],
           ['Paling banyak dijual asing', urut.filter(s => s.net[rentang][1] < 0).slice(-BANYAK).reverse()]];
    $('#hasil').innerHTML = daftar.map(([judul, isi]) =>
        `<div><div class="sech"><h2 class="t2">${judul}</h2></div><div class="grup">${
            isi.length ? isi.map(baris).join('') : '<div class="baris"><span class="sub">Tidak ada saham yang cocok.</span></div>'}</div></div>`).join('');
}

if (window.ASING) {
    const tanggal = new Date(`${ASING.tanggal}T00:00:00`).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' });
    $('#diperbarui').textContent = `Sesi terakhir ${tanggal}, ${ASING.saham.length} saham`;
    $('#isi').hidden = false;
    $('#rentang').addEventListener('click', e => {
        const tombol = e.target.closest('button');
        if (tombol) { rentang = tombol.dataset.r; gambar(); }
    });
    $('#cari').addEventListener('input', gambar);
    gambar();
} else {
    $('#diperbarui').textContent = 'Belum ada data';
    $('#kosong').hidden = false;
}
document.addEventListener('data-baru', () => window.ASING && gambar());
