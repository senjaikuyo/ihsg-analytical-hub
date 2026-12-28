/* Halaman Kalender: dividen dan laporan saham pantauan, kabar RUPS/IPO, pencatatan baru. */
(async () => {
    const tgl = t => new Date(`${t}T00:00:00`).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' });
    const kosong = t => `<div class="baris"><span class="sub">${t}</span></div>`;
    const kode = Object.keys(Pantauan.semua()).sort().slice(0, 30);
    let d;
    try {
        const res = await fetch(`/api/v1/kalender?kode=${kode.join(',')}`);
        if (!res.ok) throw new Error();
        d = await res.json();
    } catch (e) {
        $('#jadwal').innerHTML = kosong('Belum bisa dimuat. Pastikan server di laptop menyala.');
        return;
    }
    const hariIni = new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Jakarta' });
    /* Yang akan datang dulu (terdekat di atas), lalu yang sudah lewat (terbaru di atas). */
    const urut = [...d.jadwal.filter(x => x.tanggal >= hariIni).sort((a, b) => a.tanggal.localeCompare(b.tanggal)),
        ...d.jadwal.filter(x => x.tanggal < hariIni).sort((a, b) => b.tanggal.localeCompare(a.tanggal))];
    $('#jadwal').innerHTML = !kode.length ? kosong('Belum ada saham dipantau. Tambahkan lewat bintang di Screener.')
        : urut.map(x => `<a class="baris" href="saham.html?kode=${esc(x.kode)}"><span class="g"><span class="hl">${esc(x.kode)}</span><span class="sub">${esc(x.jenis)}</span></span>
            <span class="r num"><span class="hl">${tgl(x.tanggal)}</span><span class="foot">${x.tanggal >= hariIni ? 'akan datang' : 'sudah lewat'}</span></span></a>`).join('') || kosong('Yahoo tidak punya jadwal untuk saham ini.');
    $('#kabar').innerHTML = d.kabar.map(b => `<a class="baris" href="${esc(b.tautan)}" target="_blank" rel="noopener"><span class="g"><span class="hl">${esc(b.judul)}</span><span class="sub">${esc(b.sumber)}, ${tgl(b.waktu.slice(0, 10))}</span></span></a>`).join('') || kosong('Tidak ada berita terkait saat ini.');
    $('#ipo').innerHTML = d.tercatat.map(x => `<a class="baris" href="saham.html?kode=${esc(x.kode)}"><span class="g"><span class="hl">${esc(x.kode)}</span><span class="sub potong">${esc(x.nama)}</span></span>
        <span class="r num"><span class="hl">${tgl(x.tanggal)}</span></span></a>`).join('') || kosong('Tidak ada pencatatan baru dalam 6 bulan terakhir.');
})();
