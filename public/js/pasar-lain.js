/* Isi Kripto dan Emas, ditampilkan di tempat (tanpa pindah halaman) lewat tombol Ganti pasar. */
(() => {
const q = s => document.querySelector(s);
const esc = t => String(t).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const angka = (n, d = 2) => new Intl.NumberFormat('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
const tanda = (n, d = 1) => `${n > 0 ? '+' : ''}${angka(n, d)}%`;
const warna = n => (n > 0 ? 'naik' : n < 0 ? 'turun' : '');
const usd = n => `$${angka(n, n < 10 ? 4 : 2)}`;

let jenis = 'kripto', uji = null, data = [], pilih = null;


function gambar() {
    q('#pl-daftar').innerHTML = data.map(a => `<button class="baris" data-kode="${a.kode}" aria-pressed="${a.kode === pilih}">
        <span class="g"><span class="sub">${esc(a.nama)}</span></span>
        <span class="r num"><span class="hl">${usd(a.harga)}</span><span class="foot ${warna(a.persen)}">${tanda(a.persen, 2)}</span></span></button>`).join('');
    const aset = data.find(a => a.kode === pilih);
    const simbol = jenis === 'emas' ? 'OANDA:XAUUSD' : `BINANCE:${aset.kode}USDT`;
    const tema = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
    const alamat = `https://s.tradingview.com/widgetembed/?symbol=${encodeURIComponent(simbol)}&interval=D&theme=${tema}&hidesidetoolbar=1&saveimage=0&locale=id`;
    if (q('#pl-grafik').getAttribute('src') !== alamat) q('#pl-grafik').src = alamat;
    q('#pl-nama-aset').textContent = `Aturan untuk ${aset.nama}`;
    q('#pl-tanggal').textContent = `Menurut penutupan ${aset.tanggal} (UTC). Diurutkan dari hasil per tahun terbaik di masa lalu.`;
    q('#pl-aturan').innerHTML = Object.entries(uji.beli).sort((a, b) => b[1].tahunan - a[1].tahunan).map(([k, h]) => {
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
    q('#pl-catatan').textContent = `Pembanding: beli lalu diamkan saja memberi ${tanda(p.tahunan)} per tahun dengan penurunan terdalam ${angka(p.turun, 0)}%. ` +
        `Uji balik sejak ${uji.mulai}, biaya ${angka(uji.biaya, 1)}% per transaksi` +
        (jenis === 'emas' ? ' pada data emas berjangka (GC=F), tanpa bunga menginap. Aturan versi jual (short) diuji dan semuanya rugi.'
            : ' pada 10 koin yang besar sekarang, sehingga hasilnya cenderung lebih bagus daripada kenyataan.') +
        ' Hasil masa lalu tidak menjamin ke depan. Bukan saran beli atau jual.';
}

async function muat() {
    try {
        const diminta = jenis;
        const res = await fetch(`/api/v1/pasar/${diminta}`);
        const hasil = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(hasil.pesan || 'Server data belum tersambung.');
        if (diminta !== jenis) return;  // pasar sudah diganti saat menunggu
        data = hasil;
        pilih = data.some(a => a.kode === pilih) ? pilih : data[0].kode;
        q('#pl-galat').textContent = '';
        gambar();
    } catch (e) {
        q('#pl-galat').textContent = e.message === 'Failed to fetch' ? 'Server data belum tersambung.' : e.message;
    }
}

const wadah = document.createElement('main');
wadah.className = 'halaman pasar-lain';
wadah.innerHTML = `<div class="kepala"><h1 class="lt" id="pl-judul"></h1><p class="sub" id="pl-sumber"></p></div>
    <div id="pl-galat" role="alert"></div>
    <div class="grup" id="pl-daftar"></div>
    <iframe id="pl-grafik" title="Grafik harga TradingView"></iframe>
    <div class="kepala"><h2 id="pl-nama-aset"></h2><p class="sub" id="pl-tanggal"></p></div>
    <div class="grup" id="pl-aturan"></div>
    <p class="foot" id="pl-catatan"></p>`;
document.querySelector('.halaman').after(wadah);
wadah.querySelector('#pl-daftar').addEventListener('click', e => {
    const b = e.target.closest('[data-kode]');
    if (b) { pilih = b.dataset.kode; gambar(); }
});
setInterval(() => { if (!document.hidden && document.body.classList.contains('pasar-aktif')) muat(); }, 300000);

window.pasarLain = nama => {
    jenis = nama;
    uji = window.UJI_PASAR[nama];
    data = [];
    pilih = null;
    q('#pl-judul').textContent = nama === 'emas' ? 'Emas (XAUUSD)' : 'Kripto';
    q('#pl-sumber').textContent = nama === 'emas' ? 'Harga spot dalam dolar AS, bisa tertunda' : 'Harga Binance dalam USDT';
    q('#pl-daftar').innerHTML = '<p class="sub" style="padding:14px 16px">Memuat harga...</p>';
    ['#pl-aturan', '#pl-galat'].forEach(x => { q(x).textContent = ''; });
    ['#pl-nama-aset', '#pl-tanggal', '#pl-catatan'].forEach(x => { q(x).textContent = ''; });
    q('#pl-grafik').removeAttribute('src');
    muat();
};
})();
