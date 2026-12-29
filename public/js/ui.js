/* Kerangka halaman, ikon, format angka, dan grafik yang dipakai semua halaman. */
const IKON = {
    pasar: '<path d="M4 20V11M10 20V5M16 20v-6M22 20H2"/>',
    grafik: '<path d="M3 17l5-6 4 3 8-9"/><path d="M15 5h5v5"/>',
    berita: '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 9h8M8 13h8M8 17h5"/>',
    setelan: '<path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="2.5"/><circle cx="8" cy="17" r="2.5"/>',
    muat: '<path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M20 4v4h-4"/>',
    saring: '<path d="M4 5h16l-6 8v6l-4-2v-4z"/>',
    sampah: '<path d="M5 7h14M10 7V5h4v2M7 7l1 13h8l1-13M10 11v5M14 11v5"/>',
    bintang: '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.3-4.1 5.9-.9z"/>',
    lonceng: '<path d="M6 17V11a6 6 0 0 1 12 0v6l1.5 1.5h-15zM10 21h4"/>',
    tutup: '<path d="M6 6l12 12M18 6L6 18"/>',
    analisis: '<path d="M12 3a9 9 0 1 0 9 9h-9z"/><path d="M15 3.5A9 9 0 0 1 20.500 9H15z"/>',
    lanjut: '<path d="M9 5l7 7-7 7"/>',
    ganti: '<path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/>'
};
const ikon = nama => `<svg class="ik" viewBox="0 0 24 24" aria-hidden="true">${IKON[nama]}</svg>`;
const $ = sel => document.querySelector(sel);
const esc = teks => String(teks).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const angka = (n, desimal = 2) => new Intl.NumberFormat('id-ID', { minimumFractionDigits: desimal, maximumFractionDigits: desimal }).format(n);
const bertanda = (n, desimal = 2) => (n > 0 ? '+' : '') + angka(n, desimal);
const arah = n => (n > 0 ? 'naik' : n < 0 ? 'turun' : '');

const MENU = [
    { id: 'index', file: 'index.html', nama: 'Pasar' },
    { id: 'screener', file: 'screener.html', nama: 'Screener' },
    { id: 'pantauan', file: 'pantauan.html', nama: 'Pantauan' },
    { id: 'charts', file: 'charts.html', nama: 'Grafik' },
    { id: 'asing', file: 'asing.html', nama: 'Asing' },
    { id: 'global', file: 'global.html', nama: 'Global' },
    { id: 'bonds', file: 'bonds.html', nama: 'Obligasi' },
    { id: 'news', file: 'news.html', nama: 'Berita' },
    { id: 'settings', file: 'settings.html', nama: 'Setelan' },
    { id: 'ringkasan', file: 'ringkasan.html', nama: 'Ringkasan' },
    { id: 'sektor', file: 'sektor.html', nama: 'Peta sektor' },
    { id: 'pola', file: 'pola.html', nama: 'Pola candle' },
    { id: 'kalender', file: 'kalender.html', nama: 'Kalender' },
    { id: 'kalkulator', file: 'kalkulator.html', nama: 'Kalkulator' }
];
const PASAR = ['index', 'asing', 'global', 'bonds', 'news'];
const ANALISIS = ['ringkasan', 'sektor', 'pola', 'kalender', 'kalkulator'];
/* Menu utama sengaja pendek; halaman lain jadi tab di dalam Pasar dan Analisis. */
const UTAMA = [['index', 'index.html', 'pasar', 'Pasar'], ['screener', 'screener.html', 'saring', 'Screener'], ['pantauan', 'pantauan.html', 'bintang', 'Pantauan'], ['charts', 'charts.html', 'grafik', 'Grafik'], ['ringkasan', 'ringkasan.html', 'analisis', 'Analisis']];

function pasangKerangka() {
    const id = document.body.dataset.page;
    const induk = id === 'saham' ? 'screener' : PASAR.includes(id) ? 'index' : ANALISIS.includes(id) ? 'ringkasan' : id;
    const aktif = cocok => (cocok ? ' aria-current="page"' : '');
    const judul = document.body.dataset.judul;
    const menu = UTAMA.map(([t, file, ik, nama]) => `<a href="${file}"${aktif(t === induk)}>${ikon(ik)}<span>${nama}</span></a>`).join('');

    document.body.insertAdjacentHTML('afterbegin', `
        <div class="pudar"></div>
        <header class="atas">
            <a class="merek" href="index.html" aria-label="IHSG Hub, ke halaman Pasar">
                <svg viewBox="0 0 34 22" aria-hidden="true"><path class="m1" d="M1 20h32"/><path class="m2" d="M3 15l8-6 7 4 11-9"/><circle class="m3" cx="29" cy="4" r="3.6"/></svg>IHSG Hub</a>
            <span class="judulpil kaca" aria-hidden="true">${judul}</span>
            <div class="alat">
                <button class="bulat kaca tekan" id="muat-ulang" aria-label="Muat ulang data" hidden>${ikon('muat')}</button>
                <button class="bulat kaca tekan" data-ganti aria-label="Ganti pasar">${ikon('ganti')}</button>
                <a class="bulat kaca tekan gerigi" href="settings.html" aria-label="Setelan"${aktif(id === 'settings')}>${ikon('setelan')}</a>
            </div>
        </header>
        <aside class="samping kaca"><nav aria-label="Menu utama">${menu}<a href="settings.html"${aktif(id === 'settings')}>${ikon('setelan')}<span>Setelan</span></a><button type="button" data-ganti>${ikon('ganti')}<span>Ganti pasar</span></button></nav></aside>`);
    document.body.insertAdjacentHTML('beforeend', `<nav class="tabbar kaca" aria-label="Menu utama">${menu}</nav>`);

    const kelompok = PASAR.includes(id) ? PASAR : ANALISIS.includes(id) ? ANALISIS : null;
    if (kelompok) {
        const singkat = { index: 'IHSG', sektor: 'Sektor', pola: 'Pola', kalkulator: 'Hitung' };
        $('.halaman').insertAdjacentHTML('afterbegin', `<nav class="seg ${kelompok === PASAR ? 'pasar' : 'jenis'} kaca" aria-label="${kelompok === PASAR ? 'Jenis pasar' : 'Jenis analisis'}">${kelompok.map(p =>
            `<a href="${MENU.find(x => x.id === p).file}"${aktif(p === id)}>${singkat[p] || MENU.find(x => x.id === p).nama}</a>`).join('')}</nav>`);
    }
    pasangGantiPasar(judul);
    const gulir = () => {
        document.body.classList.toggle('gulir', scrollY > 4);
        document.body.classList.toggle('lewat', scrollY > 110);
    };
    addEventListener('scroll', gulir, { passive: true });
    gulir();
}

/* Ganti pasar: pilihan muncul di atas halaman, isinya berganti di tempat tanpa pindah halaman. */
const PASAR_LAIN = [['saham', 'Saham', 'Bursa Efek Indonesia'], ['kripto', 'Kripto', 'Bitcoin dan koin besar'], ['emas', 'Emas', 'XAUUSD']];
let pasarAktif = 'saham';
const muatSkrip = src => new Promise((jadi, gagal) => {
    const s = document.createElement('script');
    Object.assign(s, { src, onload: jadi, onerror: () => { s.remove(); gagal(); } });
    document.body.append(s);
});

function pasangGantiPasar(judul) {
    document.body.insertAdjacentHTML('beforeend', '<dialog class="ganti-pasar" aria-label="Ganti pasar"><div class="grup"></div></dialog>');
    const kotak = $('.ganti-pasar');
    let siap = null;
    const ganti = async nama => {
        if (nama !== 'saham') {
            siap = siap || muatSkrip('js/uji-pasar.js').then(() => muatSkrip('js/pasar-lain.js'));
            try { await siap; } catch { siap = null; return; }
        }
        pasarAktif = nama;
        document.body.classList.toggle('pasar-aktif', nama !== 'saham');
        $('.judulpil').textContent = nama === 'saham' ? judul : PASAR_LAIN.find(p => p[0] === nama)[1];
        if (nama !== 'saham') window.pasarLain(nama);
        scrollTo(0, 0);
    };
    document.addEventListener('click', e => {
        if (e.target.closest('[data-ganti]')) {
            kotak.firstChild.innerHTML = PASAR_LAIN.map(([k, n, s]) => `<button class="baris" data-pasar="${k}" aria-pressed="${k === pasarAktif}">
                <span class="g"><span class="hl">${n}</span><span class="sub">${s}</span></span></button>`).join('');
            kotak.showModal();
        }
    });
    kotak.addEventListener('click', e => {
        const b = e.target.closest('[data-pasar]');
        if (b || e.target === kotak) kotak.close();
        if (b) ganti(b.dataset.pasar);
    });
}

const tanggalPendek = t => new Date(`${t}T00:00:00`).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' });

/* Ambil JSON dari server, dengan keadaan memuat, gagal, dan coba lagi di elemen sasaran. */
async function ambilData(url, sasaran, pakai, segar = false) {
    const el = $(sasaran);
    if (!segar) {
        el.innerHTML = '<div class="baris"><span class="tulang" style="width:100%"></span></div>';
        /* Muat ulang diam-diam selama halaman terlihat; server yang membatasi seberapa sering sumber dipanggil. */
        clearInterval(el._segar);
        el._segar = setInterval(() => document.hidden || document.querySelector('dialog[open]') || ambilData(url, sasaran, pakai, true), 120000);
    }
    try {
        const res = await fetch(url);
        const d = await res.json().catch(() => null);
        if (!res.ok || !d) throw new Error(d?.pesan || 'Server data belum tersambung.');
        pakai(d);
    } catch (e) {
        if (segar) return; /* biarkan data terakhir tetap tampil */
        el.innerHTML = `<div class="baris"><span class="g sub">${esc(e.message === 'Failed to fetch' ? 'Server data belum tersambung.' : e.message)}</span><button class="chip tekan">Coba lagi</button></div>`;
        el.querySelector('button').onclick = () => ambilData(url, sasaran, pakai);
    }
}

/* Sheet kaca; <dialog> sudah menangani fokus dan tombol Esc. */
function bukaLembar(judul, isi) {
    let d = $('#lembar');
    if (!d) {
        document.body.insertAdjacentHTML('beforeend', '<dialog class="lembar" id="lembar"></dialog>');
        d = $('#lembar');
        d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-tutup]')) d.close(); });
    }
    d.innerHTML = `<div class="judul"><h2 class="t2">${judul}</h2><button data-tutup aria-label="Tutup">${ikon('tutup')}</button></div>${isi}`;
    d.showModal();
}

function sparkline(data) {
    const min = Math.min(...data), rentang = Math.max(...data) - min || 1;
    const titik = data.map((v, i) => `${(i / (data.length - 1) * 70 + 1).toFixed(1)},${(26 - (v - min) / rentang * 24).toFixed(1)}`).join(' ');
    return `<svg class="spark ${arah(data[data.length - 1] - data[0])}" viewBox="0 0 72 28" aria-hidden="true"><polyline points="${titik}"/></svg>`;
}

/* Grafik garis SVG tanpa pustaka. titik: [{label, nilai}], acuan: garis putus-putus. */
function grafikGaris(el, titik, { acuan = null, desimal = 2, nama = 'Grafik' } = {}) {
    el._gambar = () => {
        const L = el.clientWidth, T = el.clientHeight, kanan = 46, bawah = 20;
        const semua = titik.map(t => t.nilai).concat(acuan === null ? [] : [acuan]);
        let min = Math.min(...semua), max = Math.max(...semua);
        const ruang = (max - min) * 0.12 || 1;
        min -= ruang; max += ruang;
        const x = i => (titik.length < 2 ? 0 : i / (titik.length - 1)) * (L - kanan);
        const y = v => (1 - (v - min) / (max - min)) * (T - bawah);
        const jalur = titik.map((t, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(t.nilai).toFixed(1)}`).join('');
        const akhir = titik.length - 1;
        const kelas = arah(titik[akhir].nilai - (acuan === null ? titik[0].nilai : acuan));
        const sumbuY = [0.15, 0.5, 0.85].map(f => {
            const v = min + (max - min) * f;
            return `<line class="g-garis" x1="0" x2="${L - kanan}" y1="${y(v)}" y2="${y(v)}"/><text x="${L}" y="${y(v) + 4}" text-anchor="end">${angka(v, desimal > 0 && max - min < 20 ? 2 : 0)}</text>`;
        }).join('');
        const sumbuX = [0, Math.round(akhir / 2), akhir].map((i, k) =>
            `<text x="${x(i)}" y="${T - 2}" text-anchor="${['start', 'middle', 'end'][k]}">${esc(titik[i].label)}</text>`).join('');

        el.innerHTML = `<svg class="${kelas}" viewBox="0 0 ${L} ${T}" role="img" aria-label="${nama}: ${angka(titik[0].nilai, desimal)} sampai ${angka(titik[akhir].nilai, desimal)}">
            ${sumbuY}<path class="g-isi" d="${jalur}L${x(akhir)},${T - bawah}L0,${T - bawah}Z"/>
            ${acuan === null ? '' : `<line class="g-acuan" x1="0" x2="${L - kanan}" y1="${y(acuan)}" y2="${y(acuan)}"/>`}
            <path class="g-jalur" d="${jalur}"/><circle class="g-titik" r="5" cx="${x(akhir)}" cy="${y(titik[akhir].nilai)}"/>${sumbuX}</svg><div class="g-tip num"></div>`;

        const bulatan = el.querySelector('.g-titik'), tip = el.querySelector('.g-tip');
        const tunjuk = i => {
            bulatan.setAttribute('cx', x(i));
            bulatan.setAttribute('cy', y(titik[i].nilai));
            tip.style.display = 'block';
            tip.style.left = `${Math.min(Math.max(x(i), 60), L - 60)}px`;
            tip.textContent = `${titik[i].label}  ${angka(titik[i].nilai, desimal)}`;
            el._i = i;
        };
        el.onpointermove = el.onpointerdown = e => {
            const posisi = (e.clientX - el.getBoundingClientRect().left) / (L - kanan);
            tunjuk(Math.min(akhir, Math.max(0, Math.round(posisi * akhir))));
        };
        el.onpointerleave = el.onblur = () => { tip.style.display = 'none'; bulatan.setAttribute('cx', x(akhir)); bulatan.setAttribute('cy', y(titik[akhir].nilai)); };
        el.onkeydown = e => {
            const geser = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
            if (geser) { e.preventDefault(); tunjuk(Math.min(akhir, Math.max(0, (el._i ?? akhir) + geser))); }
        };
        el.tabIndex = 0;
    };
    el._gambar();
}
addEventListener('resize', () => document.querySelectorAll('.grafik').forEach(el => el._gambar && el._gambar()));

pasangKerangka();

/* Kartu satu skor strategi beserta alasan poinnya. */
function kartuSkor(nama, s, kunci) {
    const rinci = (s.alasan || []).map(a => {
        const jenis = a.poin === null || a.poin === 0 ? 'turun' : a.poin === a.maks ? 'naik' : '';
        return `<li><span>${esc(a.teks)}</span><b class="num ${jenis}">${a.poin === null ? 'batas' : `+${a.poin}/${a.maks}`}</b></li>`;
    }).join('');
    return `<article class="kartu skor">
        <div class="skor-atas"><h3 class="hl">${nama}</h3><span class="label ${esc(s.label)}">${esc(s.label)}</span></div>
        <p class="skor-angka besar num">${s.score}<small> dari 100</small></p>
        <div class="meter" aria-hidden="true"><i class="${esc(s.label)}" style="width:${s.score}%"></i><b style="left:40%"></b><b style="left:70%"></b></div>
        <p class="sub">${esc(s.insight_msg)}</p>
        ${rinci ? `<ul class="rinci">${rinci}</ul>` : ''}
        ${kunci && window.UJI ? `<details class="alasan uji-skor"><summary>Hasil uji balik skor 70 ke atas</summary>${ringkasUji(uji(kunci))}</details>` : ''}</article>`;
}
const STRATEGI = [['bsjp', 'Beli sore, jual pagi (BSJP)'], ['daytrade', 'Daytrade intraday'], ['swing', 'Swing trading']];

/* Arah stochastic: 1 naik, -1 turun. */
const arahStoch = a => (a > 0 ? '<span class="naik">naik</span>' : a < 0 ? '<span class="turun">turun</span>' : 'tetap');

/* Hasil uji balik (window.UJI dari js/uji.js, dibuat scripts/uji_strategi.py). */
const NAMA_POLA = {
    hammer: 'Hammer', inverted_hammer: 'Inverted hammer', dragonfly: 'Dragonfly doji', engulfing_naik: 'Engulfing naik',
    piercing: 'Piercing line', harami_naik: 'Harami naik', morning_star: 'Morning star', tiga_prajurit: 'Three white soldiers',
    tiga_garis: 'Three line strike', tweezer_bawah: 'Tweezer bottom', marubozu_naik: 'Marubozu hijau', doji: 'Doji',
    hanging_man: 'Hanging man', shooting_star: 'Shooting star', engulfing_turun: 'Engulfing turun', dark_cloud: 'Dark cloud cover',
    harami_turun: 'Harami turun', evening_star: 'Evening star', tiga_gagak: 'Three black crows'
};
const NAMA_STRATEGI = {
    asing20: 'Asing akumulasi 20 hari', asing: 'Asing akumulasi', rsi2_asing: 'RSI 2 + asing beli', rsi2: 'RSI 2 jenuh jual', bsjp: 'BSJP skor Kuat', nr7: 'NR7 dalam tren naik',
    donchian: 'Tembus tertinggi 20 hari', ibs: 'IBS rendah', tinggi52: 'Tembus tertinggi 52 minggu', golden: 'Golden cross 20/50',
    pantul: 'Pantulan setelah anjlok'
};
const uji = k => window.UJI?.hasil?.[k] || null;
const pct = n => `${n > 0 ? '+' : ''}${angka(n, 2)}%`;
/* Vonis jujur: arah 1 = tanda naik (bagus bila mengalahkan pasar tiap tahun), -1 = tanda turun (bagus bila kalah dari pasar tiap tahun). */
function vonis(h, arahPola = 1) {
    if (!h || h.n < 100) return ['Sampel terlalu sedikit', ''];
    const tahun = Object.values(h.lebih_tahun);
    if (arahPola < 0) {
        return h.lebih < -0.3 && tahun.every(v => v < 0) ? ['Peringatannya terbukti', 'naik']
            : ['Tidak terbukti: harga sesudahnya tidak lebih buruk dari biasanya', 'turun'];
    }
    if (h.rata > 0.3 && (h.pf || 0) >= 1.2 && tahun.every(v => v > 0)) return ['Untung dan mengalahkan pasar', 'naik'];
    if (h.lebih > 0.3 && tahun.every(v => v > 0)) return ['Mengalahkan pasar tiap tahun, tapi masih rugi saat pasar turun', 'Netral'];
    if (h.lebih > 0 && h.rata > 0) return ['Tipis', 'Netral'];
    return ['Tidak lebih baik dari beli acak', 'turun'];
}
function ringkasUji(h, arahPola = 1) {
    if (!h) return '<p class="foot">Hasil uji balik belum ada. Jalankan scripts/uji_strategi.py.</p>';
    const [teks, kelas] = vonis(h, arahPola);
    const tahun = Object.entries(h.tahun).map(([t, v]) => `${t}: ${pct(v)}`).join(', ');
    return `<div class="uji"><span class="label ${kelas}">${esc(teks)}</span>
        <div class="uji-angka"><div><b class="num">${angka(h.menang, 0)}%</b><span>peluang untung</span></div>
        <div><b class="num ${arah(h.rata)}">${pct(h.rata)}</b><span>rata-rata per transaksi, setelah biaya</span></div>
        <div><b class="num ${arah(h.lebih)}">${pct(h.lebih)}</b><span>dibanding pasar</span></div>
        <div><b class="num">${angka(h.p_lebih ?? 0, 0)}%</b><span>peluang lebih baik dari pasar</span></div>
        <div><b class="num">${angka(h.n, 0)}</b><span>transaksi diuji</span></div></div>
        <p class="foot">Per tahun setelah biaya: ${tahun}.</p></div>`;
}

/* Strategi unggulan: mengalahkan pasar rata-rata 0,3% lebih dan unggul di setiap tahun uji. */
const unggulan = () => Object.keys(NAMA_STRATEGI).filter(k => uji(k) && uji(k).n >= 100 && uji(k).lebih > 0.3
    && Object.values(uji(k).lebih_tahun).every(v => v > 0)).sort((a, b) => uji(b).lebih - uji(a).lebih);
function kartuUnggulan(k, aktif) {
    const h = uji(k), nyala = aktif.includes(k);
    return `<article class="kartu skor">
        <div class="skor-atas"><h3 class="hl">${NAMA_STRATEGI[k]}</h3><span class="label ${nyala ? 'naik' : ''}">${nyala ? 'Sinyal hari ini' : 'Belum ada sinyal'}</span></div>
        <div class="peluang"><p><b class="besar num">${angka(h.menang, 0)}%</b><span>peluang untung</span></p>
            <p><b class="besar num">${angka(h.p_lebih, 0)}%</b><span>peluang lebih baik dari pasar</span></p></div>
        <p class="sub">Rata-rata <b class="${arah(h.lebih)}">${pct(h.lebih)}</b> dibanding pasar per transaksi, ${angka(h.n, 0)} transaksi diuji. ${esc(UJI.aturan?.[k] || '')}.</p>
        <details class="alasan uji-skor"><summary>Hasil uji balik lengkap</summary>${ringkasUji(h)}</details></article>`;
}
