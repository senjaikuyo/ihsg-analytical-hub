/* Halaman Obligasi: imbal hasil (data contoh). */
const { kurva, daftar } = Contoh.obligasi;
const sepuluh = daftar.find(o => o.nama === 'SBN 10 tahun');
const bps = n => (n === 0 ? 'Tetap' : `${n > 0 ? 'Naik' : 'Turun'} ${Math.abs(n)} bps`);

$('#utama').innerHTML = `<p class="sub">Imbal hasil SBN 10 tahun</p><p class="besar num">${angka(sepuluh.yld)}%</p><p class="sub">${bps(sepuluh.bps)} dari kemarin</p>`;
grafikGaris($('#grafik'), kurva, { nama: 'Kurva imbal hasil SBN' });
$('#daftar').innerHTML = daftar.map(o =>
    `<div class="baris"><span class="g"><span class="hl">${o.nama}</span><span class="sub">${o.negara}</span></span>
     <span class="r num"><span class="hl">${angka(o.yld)}%</span><span class="foot">${bps(o.bps)}</span></span></div>`).join('');
