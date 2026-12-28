/* Portofolio: harga beli dan lot, tersimpan di perangkat ini. 1 lot = 100 lembar. */
(() => {
    const baca = () => { try { return JSON.parse(localStorage.getItem('porto')) || {}; } catch (e) { return {}; } };
    const tulis = d => { try { localStorage.setItem('porto', JSON.stringify(d)); } catch (e) { /* diblokir */ } };
    const rp = n => `Rp${angka(n, 0)}`;
    const untung = (n, modal) => `<span class="${arah(n)}">${n > 0 ? '+' : n < 0 ? '-' : ''}${rp(Math.abs(n))} (${bertanda(modal ? n / modal * 100 : 0)}%)</span>`;

    async function harga(kode) {
        if (!kode.length) return {};
        try {
            const res = await fetch(`/api/v1/harga?kode=${kode.join(',')}`);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            return await res.json();
        } catch (e) {
            return Object.fromEntries((window.SCREENER?.saham || []).filter(s => kode.includes(s.kode)).map(s => [s.kode, s]));
        }
    }

    async function gambar() {
        const porto = baca(), kode = Object.keys(porto).sort();
        const data = await harga(kode);
        let modal = 0, nilai = 0, lengkap = true;
        $('#porto').innerHTML = kode.map(k => {
            const p = porto[k], beli = p.harga * p.lot * 100, s = data[k];
            if (s) { modal += beli; nilai += s.harga * p.lot * 100; } else lengkap = false;
            return `<button class="baris" data-porto="${esc(k)}"><span class="g"><span class="hl">${esc(k)}</span><span class="sub num">${angka(p.lot, 0)} lot, beli ${angka(p.harga, 0)}</span></span>
                <span class="r num">${s ? `<span class="hl">${angka(s.harga, 0)}</span><span class="foot">${untung(s.harga * p.lot * 100 - beli, beli)}</span>` : '<span class="sub">harga belum ada</span>'}</span></button>`;
        }).join('');
        $('#porto').hidden = !kode.length;
        $('#porto-total').hidden = !kode.length || !modal;
        if (modal) $('#porto-total').innerHTML = `<p class="sub">Nilai sekarang${lengkap ? '' : ' (sebagian saham belum ada harganya)'}</p><p class="besar num">${rp(nilai)}</p>
            <p class="sub num">${untung(nilai - modal, modal)} dari modal ${rp(modal)}</p>`;
    }

    function form(kode) {
        const lama = baca()[kode];
        bukaLembar(lama ? `Ubah ${kode}` : 'Catat pembelian', `<form id="form-porto">
            ${lama ? '' : '<label class="isian">Kode saham<input name="kode" maxlength="6" required autocomplete="off" autocapitalize="characters"></label>'}
            <label class="isian">Harga beli per lembar<input name="harga" type="number" min="1" step="any" inputmode="decimal" required value="${lama?.harga ?? ''}"></label>
            <label class="isian">Jumlah lot<input name="lot" type="number" min="1" step="1" inputmode="numeric" required value="${lama?.lot ?? ''}"></label>
            <p class="foot turun" id="salah-porto" role="alert"></p>
            <button class="tombol tekan">Simpan</button>
            ${lama ? '<button type="button" class="tombol kedua tekan" id="hapus-porto" style="margin-top:8px">Hapus</button>' : ''}</form>`);
        $('#form-porto').onsubmit = e => {
            e.preventDefault();
            const f = new FormData(e.target), porto = baca();
            const k = lama ? kode : String(f.get('kode')).trim().toUpperCase();
            if (!/^[A-Z0-9]{4,6}$/.test(k) || (window.SCREENER && !lama && !SCREENER.saham.some(s => s.kode === k))) { $('#salah-porto').textContent = 'Kode saham tidak dikenal.'; return; }
            let h = Number(f.get('harga')), lot = Number(f.get('lot'));
            /* Beli lagi saham yang sama: lot dijumlah, harga dirata-rata. */
            if (!lama && porto[k]) { h = (porto[k].harga * porto[k].lot + h * lot) / (porto[k].lot + lot); lot += porto[k].lot; }
            porto[k] = { harga: h, lot };
            tulis(porto);
            $('#lembar').close();
            gambar();
        };
        if (lama) $('#hapus-porto').onclick = () => {
            if (!confirm(`Hapus ${kode} dari portofolio?`)) return;
            const porto = baca();
            delete porto[kode];
            tulis(porto);
            $('#lembar').close();
            gambar();
        };
    }

    $('#catat').addEventListener('click', () => form(null));
    $('#porto').addEventListener('click', e => { const t = e.target.closest('[data-porto]'); if (t) form(t.dataset.porto); });
    document.addEventListener('data-baru', gambar);
    setInterval(() => document.hidden || gambar(), 120000);
    gambar();
})();
