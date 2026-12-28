/* Form Telegram di Setelan. */
(() => {
    const kotak = $('#telegram');

    async function kirim(rute, isi = {}) {
        const res = await fetch(`/api/v1/telegram/${rute}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(isi) });
        const d = await res.json().catch(() => null);
        if (!res.ok || d === null) throw new Error(d?.pesan || 'Form ini hanya jalan lewat server di laptop.');
        return d;
    }

    /* Satu langkah: judul, isian, tombol. lanjut() menerima FormData. */
    function langkah(ket, isian, tombol, lanjut, lain = '') {
        kotak.innerHTML = `<form class="kartu" autocomplete="off"><p class="sub" style="margin-bottom:12px">${ket}</p>${isian}
            <p class="foot turun" role="alert"></p><button class="tombol tekan">${tombol}</button>${lain}</form>`;
        const form = kotak.querySelector('form'), salah = form.querySelector('[role=alert]'), t = form.querySelector('button');
        form.onsubmit = async e => {
            e.preventDefault();
            const data = new FormData(form);
            t.disabled = true;
            salah.textContent = '';
            try { await lanjut(data); } catch (g) { salah.textContent = g.message; t.disabled = false; }
        };
    }

    const isi = (label, nama, atribut = '') => `<label class="isian">${label}<input name="${nama}" required autocomplete="off" ${atribut}></label>`;

    async function status() {
        const s = await kirim('status');
        if (!s.kunci) return kunci();
        if (!s.masuk) return nomor();
        const lain = '<button type="button" class="tombol kedua tekan" id="ganti-kunci" style="margin-top:8px">Ganti api_id dan api_hash</button>';
        langkah(s.kanal.length ? `Masuk. Kanal yang dihitung: ${s.kanal.map(esc).join(', ')}.` : 'Masuk. Belum ada kanal yang dipilih.', '', 'Pilih kanal', kanal, lain);
        $('#ganti-kunci').onclick = kunci;
    }

    const kunci = () => langkah('Buat di my.telegram.org, menu API development tools. Disimpan di laptop dan tidak ditampilkan lagi.',
        isi('api_id', 'api_id', 'inputmode="numeric"') + isi('api_hash', 'api_hash', 'type="password"'), 'Simpan',
        async f => { await kirim('kunci', { api_id: f.get('api_id'), api_hash: f.get('api_hash') }); await status(); });

    const nomor = () => {
        langkah('Masuk dengan nomor Telegram-mu.', isi('Nomor telepon', 'nomor', 'type="tel" placeholder="+62812..."'), 'Kirim kode',
            async f => { await kirim('nomor', { nomor: f.get('nomor') }); kode(); },
            '<button type="button" class="tombol kedua tekan" id="ganti-kunci" style="margin-top:8px">Ganti api_id dan api_hash</button>');
        $('#ganti-kunci').onclick = kunci;
    };

    const kode = () => {
        langkah('Kode dikirim ke aplikasi Telegram.', isi('Kode masuk', 'kode', 'inputmode="numeric"'), 'Masuk',
            async f => { const d = await kirim('kode', { kode: f.get('kode') }); d.sandi ? sandi() : await kanal(); },
            '<button type="button" class="tombol kedua tekan" id="ulang" style="margin-top:8px">Minta kode baru</button>');
        $('#ulang').onclick = nomor;
    };

    const sandi = () => langkah('Akunmu memakai verifikasi dua langkah.', isi('Kata sandi', 'sandi', 'type="password"'), 'Masuk',
        async f => { await kirim('sandi', { sandi: f.get('sandi') }); await kanal(); });

    async function kanal() {
        const daftar = await kirim('kanal');
        const baris = daftar.map(k => `<label class="baris"><span class="g"><span class="hl">${esc(k.nama)}</span></span><input type="checkbox" name="id" value="${esc(k.id)}"${k.dipilih ? ' checked' : ''}></label>`).join('');
        langkah('Centang kanal dan grup soal saham saja.', `<div class="grup pilih-kanal">${baris || '<p class="sub">Belum mengikuti kanal apa pun.</p>'}</div>`, 'Simpan pilihan',
            async f => { await kirim('simpan', { id: f.getAll('id') }); await status(); });
    }

    /* Tanpa server laptop (misalnya di Vercel) bagian ini disembunyikan. */
    fetch('/api/v1/status').then(r => { if (!r.ok) throw new Error(); return status(); })
        .catch(e => { if (e.message) kotak.textContent = e.message; else $('#bagian-telegram').hidden = true; });
})();

/* Kanal publik: dibaca dari halaman web t.me/s, tidak perlu login. */
(() => {
    const kotak = $('#kanal-publik');

    async function kirim(rute, isi = {}) {
        const res = await fetch(`/api/v1/telegram/publik${rute}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(isi) });
        const d = await res.json().catch(() => null);
        if (!res.ok || d === null) throw new Error(d?.pesan || 'Hanya jalan lewat server di laptop.');
        return d;
    }

    function gambar(daftar) {
        $('#daftar-publik').hidden = !daftar.length;
        $('#daftar-publik').innerHTML = daftar.map(k => `<div class="baris"><span class="g"><span class="hl">${esc(k.judul)}</span><span class="sub">t.me/${esc(k.nama)}</span></span>
            <button class="hapus" data-nama="${esc(k.nama)}" aria-label="Hapus ${esc(k.judul)}">${ikon('sampah')}</button></div>`).join('');
    }

    kotak.addEventListener('click', async e => {
        const t = e.target.closest('[data-nama]');
        if (t) gambar(await kirim('/hapus', { nama: t.dataset.nama }));
    });
    $('#tambah-publik').addEventListener('submit', async e => {
        e.preventDefault();
        const tombol = e.target.querySelector('button'), salah = $('#salah-publik');
        tombol.disabled = true;
        salah.textContent = '';
        try {
            gambar(await kirim('/tambah', { nama: e.target.nama.value }));
            e.target.reset();
        } catch (g) { salah.textContent = g.message; }
        tombol.disabled = false;
    });
    kirim('').then(gambar).catch(() => { $('#bagian-publik').hidden = true; });
})();
