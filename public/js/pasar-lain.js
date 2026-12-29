/* Halaman Kripto dan Emas: harga, status aturan hari ini, dan hasil uji baliknya. */
const $ = s => document.querySelector(s);
const esc = t => String(t).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const angka = (n, d = 2) => new Intl.NumberFormat('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
const tanda = (n, d = 1) => `${n > 0 ? '+' : ''}${angka(n, d)}%`;
const warna = n => (n > 0 ? 'naik' : n < 0 ? 'turun' : '');
const usd = n => `$${angka(n, n < 10 ? 4 : 2)}`;

const jenis = new URLSearchParams(location.search).get('jenis') === 'emas' ? 'emas' : 'kripto';
const uji = window.UJI_PASAR[jenis];
let data = [], pilih = null;

$(`[data-jenis=${jenis}]`).setAttribute('aria-current', 'page');
$('#judul').textContent = jenis === 'emas' ? 'Emas (XAUUSD)' : 'Kripto';
$('#sumber').textContent = jenis === 'emas' ? 'Harga spot dalam dolar AS, bisa tertunda' : 'Harga Binance dalam USDT';

function gambar() {
    $('#daftar').innerHTML = data.map(a => `<button class="baris" data-kode="${a.kode}" aria-pressed="${a.kode === pilih}">
        <span class="g"><span class="sub">${esc(a.nama)}</span></span>
        <span class="r num"><span class="hl">${usd(a.harga)}</span><span class="foot ${warna(a.persen)}">${tanda(a.persen, 2)}</span></span></button>`).join('');
    const aset = data.find(a => a.kode === pilih);
    const simbol = jenis === 'emas' ? 'OANDA:XAUUSD' : `BINANCE:${aset.kode}USDT`;
    const tema = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
    const alamat = `https://s.tradingview.com/widgetembed/?symbol=${encodeURIComponent(simbol)}&interval=D&theme=${tema}&hidesidetoolbar=1&saveimage=0&locale=id`;
    if ($('#grafik').getAttribute('src') !== alamat) $('#grafik').src = alamat;
    $('#nama-aset').textContent = `Aturan untuk ${aset.nama}`;
    $('#tanggal').textContent = `Menurut penutupan ${aset.tanggal} (UTC). Diurutkan dari hasil per tahun terbaik di masa lalu.`;
    $('#aturan').innerHTML = Object.entries(uji.beli).sort((a, b) => b[1].tahunan - a[1].tahunan).map(([k, h]) => {
        const s = aset.aturan[k], info = window.UJI_PASAR.aturan[k];
        const status = s.pegang ? (s.baru ? 'Sinyal beli baru' : 'Sedang pegang') : (s.baru ? 'Sinyal keluar baru' : 'Di luar pasar');
        const baris = (label, x) => x ? `<p>${label}: ${tanda(x.tahunan)} per tahun, menang ${angka(x.menang, 0)}% dari ${x.n} transaksi.</p>` : '';
        return `<div><div class="baris"><span class="g"><span class="hl">${info.nama}</span><span class="sub ${s.pegang ? 'naik' : ''}">${status}</span></span>
            <span class="r num"><span class="hl ${warna(h.tahunan)}">${tanda(h.tahunan)}</span><span class="foot">per tahun, menang ${angka(h.menang, 0)}%</span></span></div>
            <details class="alasan"><summary>Aturan dan hasil uji</summary><p>${esc(info.isi)}</p>
            ${baris(`${uji.mulai} sampai ${uji.tengah - 1}`, h.awal)}${baris(`${uji.tengah} sampai sekarang`, h.akhir)}
            <p>Rata-rata per transaksi ${tanda(h.rata, 2)}. Penurunan terdalam ${angka(h.turun, 0)}%.</p></details></div>`;
    }).join('');
    const p = uji.pegang;
    $('#catatan').textContent = `Pembanding: beli lalu diamkan saja memberi ${tanda(p.tahunan)} per tahun dengan penurunan terdalam ${angka(p.turun, 0)}%. ` +
        `Uji balik sejak ${uji.mulai}, biaya ${angka(uji.biaya, 1)}% per transaksi` +
        (jenis === 'emas' ? ' pada data emas berjangka (GC=F), tanpa bunga menginap. Aturan versi jual (short) diuji dan semuanya rugi.'
            : ' pada 10 koin yang besar sekarang, sehingga hasilnya cenderung lebih bagus daripada kenyataan.') +
        ' Hasil masa lalu tidak menjamin ke depan. Bukan saran beli atau jual.';
}

async function muat() {
    try {
        const res = await fetch(`/api/v1/pasar/${jenis}`);
        const hasil = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(hasil.pesan || 'Server data belum tersambung.');
        data = hasil;
        pilih = data.some(a => a.kode === pilih) ? pilih : data[0].kode;
        $('#galat').textContent = '';
        gambar();
    } catch (e) {
        $('#galat').textContent = e.message === 'Failed to fetch' ? 'Server data belum tersambung.' : e.message;
    }
}
$('#daftar').addEventListener('click', e => {
    const b = e.target.closest('[data-kode]');
    if (b) { pilih = b.dataset.kode; gambar(); }
});
muat();
setInterval(() => { if (!document.hidden) muat(); }, 300000);
