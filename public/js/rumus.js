/* Screener rumus: dua bawaan dan buatan sendiri (tersimpan di perangkat ini). */
const RUMUS_BAWAAN = [
    { id: 'ara', nama: 'ARA', rumus: `weekly stoch_k(10, 5) <= 10
and weekly stoch_d(10, 5, 5) <= 20
and weekly stoch_k(10, 5) < weekly stoch_d(10, 5, 5)
and weekly sma(50) > weekly sma(20)
and weekly sma(20) > weekly sma(100)
and weekly sma(100) > weekly sma(5)
and weekly close < weekly sma(5)` },
    { id: 'screener-2', nama: 'Screener 2', rumus: `prev close < prev open*0.97
and open < prev close
and close > prev close+(prev open- prev close)/2
and value > 1b
and price > 60
and price < 500
and code not contains "_"` },
    { id: 'stoch-murah', nama: 'Stochastic slow murah', rumus: `prev weekly stoch_k(10, 5) <= prev weekly stoch_d(10, 5, 5)
and weekly stoch_k(10, 5) >= weekly stoch_d(10, 5, 5)
and (weekly stoch_k(10, 5) <= 25 or weekly stoch_d(10, 5, 5) <= 25)
and weekly volume > 100000` },
    { id: 'volume-meledak', nama: 'Volume meledak', rumus: `volume > 3 * sma("volume", 20)
and close > prev close
and value > 5b` },
    { id: 'golden-cross', nama: 'Golden cross 5/20', rumus: `prev sma(5) <= prev sma(20)
and sma(5) > sma(20)
and value > 5b` }
];
const Rumus = (() => {
    const baca = () => { try { return JSON.parse(localStorage.getItem('rumus')) || []; } catch (e) { return []; } };
    const tulis = d => { try { localStorage.setItem('rumus', JSON.stringify(d)); } catch (e) { /* diblokir */ } };
    /* Rumus bawaan yang dihapus hanya disembunyikan di perangkat ini, bisa dikembalikan. */
    const disembunyikan = () => { try { return JSON.parse(localStorage.getItem('rumus-sembunyi')) || []; } catch (e) { return []; } };
    const sembunyikan = d => { try { localStorage.setItem('rumus-sembunyi', JSON.stringify(d)); } catch (e) { /* diblokir */ } };
    const semua = () => [...RUMUS_BAWAAN.filter(r => !disembunyikan().includes(r.id)), ...baca()];
    let pilih = null, cocok = null, urutan = 0, sibuk = false;

    async function jalankan(teks) {
        const res = await fetch('/api/v1/rumus', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ rumus: teks }) });
        const d = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(d.pesan || 'Server data belum tersambung.');
        return d;
    }

    /* Daftar screener tampil langsung; rumus buatan sendiri punya tombol hapus. */
    function daftar() {
        const baris = (id, nama, ket, sendiri) => `<div class="baris"><button class="g pilih" data-rumus="${esc(id)}" aria-pressed="${(pilih || '') === id}">
            <span class="centang" aria-hidden="true"></span><span class="teks"><span class="hl">${esc(nama)}</span><span class="sub">${ket}</span></span></button>
            ${sendiri ? `<button class="hapus" data-hapus="${esc(id)}" aria-label="Hapus ${esc(nama)}">${ikon('sampah')}</button>` : ''}</div>`;
        $('#rumus').innerHTML = baris('', 'Semua saham', 'Tanpa rumus')
            + semua().map(r => baris(r.id, r.nama, RUMUS_BAWAAN.includes(r) ? 'Bawaan' : 'Buatanmu', true)).join('');
        $('#pulihkan').hidden = !disembunyikan().length;
    }

    function hapus(id) {
        const r = semua().find(x => x.id === id);
        if (!r || !confirm(`Hapus rumus "${r.nama}"?`)) return false;
        if (RUMUS_BAWAAN.includes(r)) sembunyikan([...disembunyikan(), id]);
        else tulis(baca().filter(x => x.id !== id));
        if (pilih === id) pakai(null);
        else daftar();
        return true;
    }

    /* diam: hitung ulang setelah sinkron tanpa mengosongkan daftar. */
    async function pakai(id, diam = false) {
        const giliran = ++urutan;
        pilih = id || null;
        daftar();
        const r = semua().find(x => x.id === pilih);
        $('#info-rumus').hidden = !r;
        if (!r) { cocok = null; sibuk = false; gambar(); return; }
        if (!diam) {
            sibuk = true;
            cocok = new Set();
            $('#status-rumus').textContent = 'Menghitung semua saham';
        }
        $('#isi-rumus').textContent = r.rumus;
        $('#ubah-rumus').hidden = RUMUS_BAWAAN.includes(r);
        gambar();
        try {
            const d = await jalankan(r.rumus);
            if (giliran !== urutan) return;
            sibuk = false;
            cocok = new Set(d.cocok);
            $('#status-rumus').textContent = `${r.nama}: ${d.cocok.length} dari ${d.diperiksa} saham, data ${tanggalPendek(d.tanggal)}`;
        } catch (e) {
            if (giliran !== urutan) return;
            sibuk = false;
            $('#status-rumus').textContent = e.message;
        }
        if (!diam) tampil = PER_HALAMAN;
        gambar();
    }

    function sunting(r) {
        bukaLembar(r ? 'Ubah rumus' : 'Tambah rumus', `<form id="form-rumus">
            <label class="isian">Nama<input name="nama" maxlength="30" required value="${r ? esc(r.nama) : ''}"></label>
            <label class="isian">Rumus<textarea name="rumus" rows="8" required spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="close > sma(20) and value > 1b">${r ? esc(r.rumus) : ''}</textarea></label>
            <p class="foot">Bisa dipakai: open, high, low, close, price, volume, value, sma, ema, rsi, stoch_k, stoch_d, macd, hhv, llv, prev, weekly, monthly, and, or, not.</p>
            <p class="foot turun" id="salah-rumus" role="alert"></p>
            <button class="tombol tekan">Simpan dan jalankan</button>
            ${r ? '<button type="button" class="tombol kedua tekan" id="hapus-rumus">Hapus</button>' : ''}</form>`);
        const form = $('#form-rumus');
        form.onsubmit = async e => {
            e.preventDefault();
            const f = new FormData(form), baru = { id: r ? r.id : `u${Date.now()}`, nama: f.get('nama').trim(), rumus: f.get('rumus').trim() };
            $('#salah-rumus').textContent = 'Memeriksa rumus';
            try { await jalankan(baru.rumus); }
            catch (err) { $('#salah-rumus').textContent = err.message; return; }
            tulis([...baca().filter(x => x.id !== baru.id), baru]);
            $('#lembar').close();
            pakai(baru.id);
        };
        if (r) $('#hapus-rumus').onclick = () => { if (hapus(r.id)) $('#lembar').close(); };
    }

    function mulai() {
        $('#rumus').addEventListener('click', e => {
            const buang = e.target.closest('[data-hapus]');
            if (buang) { hapus(buang.dataset.hapus); return; }
            const t = e.target.closest('[data-rumus]');
            if (t) pakai(t.dataset.rumus);
        });
        $('#tambah-rumus').addEventListener('click', () => sunting(null));
        $('#pulihkan').addEventListener('click', () => { sembunyikan([]); daftar(); });
        $('#ubah-rumus').addEventListener('click', () => sunting(baca().find(x => x.id === pilih)));
        daftar();
    }

    return { mulai, ulang: () => pilih && pakai(pilih, true), sibuk: () => sibuk, lolos: kode => !cocok || cocok.has(kode) };
})();
