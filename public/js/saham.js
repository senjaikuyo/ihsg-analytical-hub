/* Halaman detail satu saham: saham.html?kode=BBCA */
const kode = (new URLSearchParams(location.search).get('kode') || 'BBCA').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 6);
const besar = n => {
    if (n === null || n === undefined) return '-';
    const a = Math.abs(n);
    const [bagi, satuan] = a >= 1e12 ? [1e12, ' T'] : a >= 1e9 ? [1e9, ' M'] : [1e6, ' jt'];
    return angka(n / bagi, 1) + satuan;
};
const ada = (n, format) => (n === null || n === undefined ? '-' : format(n));
const baris = (nama, nilai, ket = '') => `<div class="baris"><span class="g"><span class="hl">${nama}</span>${ket ? `<span class="sub">${ket}</span>` : ''}</span><span class="r num"><span class="hl">${nilai}</span></span></div>`;

document.title = `${kode} | IHSG Hub`;
$('#judul').textContent = kode;
$('#ke-kalkulator').href = `kalkulator.html?kode=${kode}`;
$('#bintang').innerHTML = bintang(kode);
grafikTradingView($('#grafik'), `IDX:${kode}`);

const s = window.SCREENER?.saham.find(x => x.kode === kode);
if (s) {
    $('#nama').textContent = s.nama;
    $('#ringkas').innerHTML = `<p class="besar num">${angka(s.harga, 0)}</p><p><span class="label num ${arah(s.persen)}">${bertanda(s.persen)}%</span></p>
        <p class="foot" style="margin-top:8px">Penutupan ${new Date(`${SCREENER.tanggal}T00:00:00`).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })}. RSI ${ada(s.rsi, v => angka(v, 0))}, BSJP ${s.bsjp ?? '-'}, Daytrade ${s.daytrade ?? '-'}, Swing ${s.swing ?? '-'}.</p>`;
    $('#ringkas').hidden = false;
}

const asing = window.ASING?.saham.find(x => x.kode === kode);
$('#asing').innerHTML = asing
    ? ['1', '5', '20'].map(n => {
        const [lembar, rp] = asing.net[n];
        return baris(`${n} hari bursa`, `<span class="${arah(rp)}">${rp > 0 ? '+' : ''}Rp${besar(rp)}</span>`, `${bertanda(lembar / 100, 0)} lot`);
    }).join('') + `<div class="baris"><span class="foot">Sampai ${ASING.tanggal}, sumber risan/saham-id. Nilai rupiah perkiraan.</span></div>`
    : '<div class="baris"><span class="sub">Data net asing belum diambil untuk saham ini.</span></div>';

fetch(`/api/v1/saham/${kode}/skor`).then(r => (r.ok ? r.json() : null)).then(d => {
    if (!d) return;
    $('#stoch').innerHTML = [['harian', 'Harian'], ['mingguan', 'Mingguan']].map(([k, nama]) => {
        const x = d.stoch[k];
        return `<div class="baris"><span class="g"><span class="hl">${nama}</span></span><span class="r num">${x
            ? `<span class="hl">%K ${angka(x.k, 1)} ${arahStoch(x.arah_k)}</span><span class="foot">%D ${angka(x.d, 1)} ${arahStoch(x.arah_d)}</span>`
            : '<span class="sub">data belum cukup</span>'}</span></div>`;
    }).join('');
    $('#skor').innerHTML = (window.UJI ? unggulan().map(k => kartuUnggulan(k, d.sinyal || [])).join('') : '')
        + STRATEGI.map(([k, nama]) => kartuSkor(nama, d[k], k)).join('');
    gambarTeruji(d.sinyal || []);
    $('#bagian-skor').hidden = false;
}).catch(() => {});

async function muat() {
    try {
        const res = await fetch(`/api/v1/saham/${kode}`);
        const d = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(d.pesan || 'Server data belum tersambung.');
        $('#nama').textContent = d.nama;
        const asingUang = d.mata_uang && d.mata_uang !== 'IDR';
        $('#valuasi').innerHTML = [['Kapitalisasi', ada(d.kapitalisasi, v => `Rp${besar(v)}`)], ['PER', ada(d.per, v => `${angka(v)}x`)],
            ['PBV', asingUang ? '-' : ada(d.pbv, v => `${angka(v)}x`)], ['ROE', ada(d.roe, v => `${angka(v * 100)}%`)], ['Imbal dividen', ada(d.yield, v => `${angka(v)}%`)],
            ['Sektor', esc(s?.sektor || d.sektor || '-')]].map(([k, v]) => `<div><b class="num">${v}</b><span>${k}</span></div>`).join('');
        $('#catatan-uang').textContent = asingUang ? `Laporan keuangan dalam ${d.mata_uang}. PBV disembunyikan karena Yahoo mencampurnya dengan harga rupiah.` : '';
        $('#profil').innerHTML = `<p class="sub">${esc(d.industri || '')}</p><p class="ringkas-teks">${esc(d.profil || 'Profil tidak tersedia.')}</p>` +
            (/^https?:\/\//.test(d.situs || '') ? `<a class="tautan" href="${esc(d.situs)}" target="_blank" rel="noopener">${esc(d.situs)}</a>` : '');
        const neraca = Object.fromEntries(d.neraca.map(n => [n.tahun, n]));
        $('#keuangan').innerHTML = d.laba_rugi.length ? d.laba_rugi.map(t => {
            const n = neraca[t.tahun] || {};
            return `<div class="baris"><span class="g"><span class="hl">${t.tahun}</span><span class="sub num">Aset ${besar(n.aset)}, ekuitas ${besar(n.ekuitas)}, utang ${besar(n.utang)}</span></span>
                <span class="r num"><span class="hl">${besar(t.laba)}</span>${t.pendapatan === null ? '' : `<span class="foot">pendapatan ${besar(t.pendapatan)}</span>`}</span></div>`;
        }).join('') : '<div class="baris"><span class="sub">Laporan keuangan tidak tersedia.</span></div>';
        $('#dividen').innerHTML = d.dividen.length ? d.dividen.map(x => baris(x.tanggal, `Rp${angka(x.per_saham, 0)}`)).join('')
            : '<div class="baris"><span class="sub">Belum ada catatan dividen.</span></div>';
    } catch (e) {
        $('#galat').innerHTML = `<span>${esc(e.message === 'Failed to fetch' ? 'Server data belum tersambung.' : e.message)}</span><button id="coba">Coba lagi</button>`;
        $('#coba').onclick = () => { $('#galat').innerHTML = ''; muat(); };
        ['#valuasi', '#profil', '#keuangan', '#dividen'].forEach(x => { $(x).innerHTML = '<p class="sub" style="padding:12px 16px">Belum ada data.</p>'; });
    }
}
muat();

/* Strategi hasil riset yang diuji balik di BEI; diurutkan dari yang paling mengalahkan pasar. */
function gambarTeruji(aktif) {
    if (!window.UJI) return;
    const atas = unggulan();
    const urut = Object.keys(NAMA_STRATEGI).filter(k => uji(k) && !atas.includes(k)).sort((a, b) => uji(b).lebih - uji(a).lebih);
    $('#teruji').innerHTML = urut.map(k => {
        const h = uji(k), nyala = aktif.includes(k);
        return `<div><div class="baris"><span class="g"><span class="hl">${NAMA_STRATEGI[k]}</span>
            <span class="sub">${nyala ? '<span class="naik">Sinyal aktif hari ini</span>' : 'Tidak ada sinyal hari ini'}, menang ${angka(h.menang, 0)}%</span></span>
            <span class="r num"><span class="hl ${arah(h.lebih)}">${pct(h.lebih)}</span><span class="foot">dari pasar</span></span></div>
            <details class="alasan"><summary>Aturan dan hasil uji</summary><p>${esc(UJI.aturan?.[k] || '')}</p>${ringkasUji(h)}</details></div>`;
    }).join('');
    $('#bagian-teruji').hidden = false;
}
