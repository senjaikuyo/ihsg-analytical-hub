/* Daftar pantauan (tersimpan di perangkat) dan peringatannya. Dimuat di semua halaman. */
const Pantauan = (() => {
    const baca = kunci => { try { return JSON.parse(localStorage.getItem(kunci)) || {}; } catch (e) { return {}; } };
    const tulis = (kunci, isi) => { try { localStorage.setItem(kunci, JSON.stringify(isi)); } catch (e) { /* diblokir */ } };
    const semua = () => baca('pantauan');
    const ada = kode => kode in semua();
    function simpan(kode, aturan) { const p = semua(); p[kode] = aturan; tulis('pantauan', p); }
    function hapus(kode) { const p = semua(); delete p[kode]; tulis('pantauan', p); }
    function alih(kode) { ada(kode) ? hapus(kode) : simpan(kode, {}); return ada(kode); }

    const NAMA_SKOR = { bsjp: 'BSJP', daytrade: 'Daytrade', swing: 'Swing' };

    /* Harga terbaru dari API; kalau server tidak ada, pakai cuplikan screener bila dimuat. */
    async function harga() {
        const kode = Object.keys(semua());
        if (!kode.length) return { data: {}, langsung: true };
        try {
            const res = await fetch(`/api/v1/harga?kode=${kode.join(',')}`);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            return { data: await res.json(), langsung: true };
        } catch (e) {
            const cadangan = (window.SCREENER?.saham || []).filter(s => kode.includes(s.kode));
            return { data: Object.fromEntries(cadangan.map(s => [s.kode, s])), langsung: false };
        }
    }

    function pesan(kode, aturan, s) {
        const hasil = [];
        if (aturan.atas && s.harga >= aturan.atas) hasil.push(`${kode} ${angka(s.harga, 0)}, sudah di atas ${angka(aturan.atas, 0)}`);
        if (aturan.bawah && s.harga <= aturan.bawah) hasil.push(`${kode} ${angka(s.harga, 0)}, sudah di bawah ${angka(aturan.bawah, 0)}`);
        if (aturan.sinyal && s[aturan.sinyal] >= 70) hasil.push(`${kode}: skor ${NAMA_SKOR[aturan.sinyal]} ${s[aturan.sinyal]}`);
        return hasil;
    }

    /* Setiap peringatan muncul sekali per tanggal data. */
    async function periksa() {
        const { data } = await harga();
        const sudah = baca('peringatan'), baru = [];
        for (const [kode, aturan] of Object.entries(semua())) {
            const s = data[kode];
            if (!s) continue;
            for (const teks of pesan(kode, aturan, s)) {
                const kunci = `${s.tanggal || window.SCREENER?.tanggal}|${kode}|${teks.replace(/ [\d.]+,/, ',')}`;
                if (!sudah[kunci]) { sudah[kunci] = 1; baru.push(teks); }
            }
        }
        if (!baru.length) return;
        tulis('peringatan', sudah);
        tampilkan(baru);
        if (window.Notification && Notification.permission === 'granted') {
            try { new Notification('IHSG Hub', { body: baru.join('\n') }); } catch (e) { /* sebagian HP menolak */ }
        }
    }

    function tampilkan(daftar) {
        let el = document.querySelector('#pesan');
        if (!el) {
            document.body.insertAdjacentHTML('beforeend', '<div class="pesan kaca" id="pesan" role="status"></div>');
            el = document.querySelector('#pesan');
            el.onclick = () => el.remove();
        }
        el.insertAdjacentHTML('beforeend', daftar.map(t => `<p>${esc(t)}</p>`).join(''));
    }

    addEventListener('load', () => { periksa(); setInterval(periksa, 120000); });
    return { semua, ada, simpan, hapus, alih, harga, NAMA_SKOR };
})();

/* Tombol bintang di mana pun: <button data-pantau="BBCA"> */
const bintang = kode => `<button class="bintang" data-pantau="${esc(kode)}" aria-pressed="${Pantauan.ada(kode)}" aria-label="Pantau ${esc(kode)}">${ikon('bintang')}</button>`;
document.addEventListener('click', e => {
    const tombol = e.target.closest('[data-pantau]');
    if (!tombol) return;
    tombol.setAttribute('aria-pressed', Pantauan.alih(tombol.dataset.pantau));
    document.dispatchEvent(new Event('pantauan-berubah'));
});
