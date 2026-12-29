/* Halaman Screener: saring semua saham dari cuplikan data harian. */
const PER_HALAMAN = 50;
let tampil = PER_HALAMAN;
const jt = n => (n >= 1e12 ? `${angka(n / 1e12, 1)} T` : n >= 1e9 ? `${angka(n / 1e9, 1)} M` : n >= 1e6 ? `${angka(n / 1e6, 1)} jt` : angka(n, 0));

const nilaiInput = id => ($(`#${id}`).value === '' ? null : Number($(`#${id}`).value));
const dalam = (v, min, max) => (min === null && max === null) || (v !== null && (min === null || v >= min) && (max === null || v <= max));

/* Net asing 5 hari (rupiah) per kode; null bila datanya tidak ada. */
let asing = {};
const bacaAsing = () => { asing = Object.fromEntries((window.ASING?.saham || []).map(s => [s.kode, s.net['5'][1]])); };
bacaAsing();
document.addEventListener('data-baru', bacaAsing);

function saring() {
    const cari = $('#cari').value.trim().toUpperCase(), sektor = $('#sektor').value, posisi = $('#posisi').value,
        strategi = $('#strategi').value, skorMin = nilaiInput('skor'), arahAsing = $('#asing').value, volumeMin = nilaiInput('volume'), urut = $('#urut').value;
    const batas = id => [nilaiInput(`${id}-min`), nilaiInput(`${id}-maks`)];
    const harga = batas('harga'), persen = batas('persen'), rsi = batas('rsi');

    return window.SCREENER.saham.filter(s => Rumus.lolos(s.kode) &&
        (!cari || s.kode.includes(cari) || s.nama.toUpperCase().includes(cari)) &&
        (!sektor || s.sektor === sektor) &&
        (!arahAsing || (arahAsing === 'beli' ? asing[s.kode] > 0 : asing[s.kode] < 0)) &&
        dalam(s.harga, ...harga) && dalam(s.persen, ...persen) && dalam(s.rsi, ...rsi) &&
        (volumeMin === null || s.volume / 100 >= volumeMin) &&
        (!posisi || (s[posisi.slice(1)] !== null && (posisi[0] === '>' ? s.harga > s[posisi.slice(1)] : s.harga < s[posisi.slice(1)]))) &&
        (skorMin === null || (s[strategi] !== null && s[strategi] >= skorMin))
    ).sort((a, b) => {
        if (urut === 'kode') return a.kode.localeCompare(b.kode);
        const isi = s => (urut === 'asing' ? asing[s.kode] : s[urut]) ?? -Infinity;
        return isi(b) === isi(a) ? 0 : isi(b) - isi(a);
    });
}

function gambar() {
    const hasil = saring(), strategi = $('#strategi').value;
    if (Rumus.sibuk()) {
        $('#jumlah').textContent = 'Menghitung';
        $('#hasil').innerHTML = '<div class="baris"><span class="tulang" style="width:100%"></span></div>';
        $('#lagi').hidden = true;
        return;
    }
    $('#jumlah').textContent = `${hasil.length} saham cocok`;
    const kop = `<div class="baris kop hanya-lebar"><span>Saham</span><span>Harga</span><span>Ubah</span><span>RSI</span><span>${Pantauan.NAMA_SKOR[strategi]}</span><span>Stoch hari</span><span>Stoch minggu</span><span>Nilai</span><span></span></div>`;
    const stoch = (s, k) => (s.stoch?.[k] ? `${angka(s.stoch[k].k, 0)} ${arahStoch(s.stoch[k].arah_k)}` : '-');
    const denganAsing = $('#asing').value || $('#urut').value === 'asing';
    $('#hasil').innerHTML = hasil.length ? kop + hasil.slice(0, tampil).map(s => `<div class="baris">
        <a class="g" href="saham.html?kode=${s.kode}"><span class="hl">${s.kode}</span><span class="sub potong">${esc(s.nama)}</span>
            <span class="foot num hanya-sempit">RSI ${s.rsi === null ? '-' : angka(s.rsi, 0)}, ${Pantauan.NAMA_SKOR[strategi]} ${s[strategi] ?? '-'}, nilai ${jt(s.nilai)}</span><span class="foot num hanya-sempit">Stoch %K: hari ${stoch(s, 'harian')}, minggu ${stoch(s, 'mingguan')}</span>${denganAsing && asing[s.kode] !== undefined ? `<span class="foot num">Asing 5 hari ${asing[s.kode] < 0 ? '-' : '+'}${jt(Math.abs(asing[s.kode]))}</span>` : ''}</a>
        <span class="r num"><span class="hl">${angka(s.harga, 0)}</span><span class="foot ${arah(s.persen)}">${bertanda(s.persen)}%</span></span>
        <span class="hanya-lebar num">${s.rsi === null ? '-' : angka(s.rsi, 0)}</span><span class="hanya-lebar num">${s[strategi] ?? '-'}</span>
        <span class="hanya-lebar num">${stoch(s, 'harian')}</span><span class="hanya-lebar num">${stoch(s, 'mingguan')}</span><span class="hanya-lebar num">${jt(s.nilai)}</span>
        ${bintang(s.kode)}</div>`).join('') : '<div class="baris"><span class="sub">Tidak ada saham yang cocok. Longgarkan saringannya.</span></div>';
    $('#lagi').hidden = hasil.length <= tampil;
}

if (window.SCREENER) {
    const judul = () => {
        const jam = SCREENER.diperbarui ? new Date(SCREENER.diperbarui).toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' }) : '';
        $('#diperbarui').textContent = `Data ${tanggalPendek(SCREENER.tanggal)}, ${SCREENER.saham.length} saham${jam ? `, disinkron ${jam}` : ''}`;
    };
    judul();
    document.addEventListener('data-baru', () => { judul(); Rumus.ulang(); gambar(); });
    $('#sektor').insertAdjacentHTML('beforeend', [...new Set(SCREENER.saham.map(s => s.sektor).filter(Boolean))].sort().map(s => `<option>${esc(s)}</option>`).join(''));
    $('#isi').hidden = false;
    if (matchMedia('(min-width:1200px)').matches) $('#saringan').open = true;
    $('#isi').addEventListener('input', () => { tampil = PER_HALAMAN; gambar(); });
    $('#kosongkan').addEventListener('click', () => { $('#formulir').reset(); tampil = PER_HALAMAN; gambar(); });
    $('#formulir').addEventListener('submit', e => e.preventDefault());
    $('#lagi').addEventListener('click', () => { tampil += PER_HALAMAN; gambar(); });
    Rumus.mulai();
    gambar();
} else {
    $('#diperbarui').textContent = 'Belum ada data';
    $('#kosong').hidden = false;
}
