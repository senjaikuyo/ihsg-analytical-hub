/* Ambil analisis IHSG dari API; kalau gagal, jatuh ke data contoh. */
const Pasar = (() => {
    /* Dibuka langsung dari file: coba server laptop. Selain itu API satu alamat dengan halaman. */
    const API = (location.protocol === 'file:' ? 'http://127.0.0.1:8010' : '') + '/api/v1/market/analysis';

    async function ambil() {
        if (Setelan.nilai.contoh) return { data: Contoh.analisis, contoh: true };
        const batal = new AbortController();
        const waktu = setTimeout(() => batal.abort(), 10000);
        try {
            const res = await fetch(API, { signal: batal.signal });
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            return { data: await res.json(), contoh: false };
        } catch (e) {
            console.warn('API tidak tersedia, memakai data contoh:', e.message);
            return { data: Contoh.analisis, contoh: true, gagal: true };
        } finally {
            clearTimeout(waktu);
        }
    }

    /* Tombol muat ulang, kotak status, dan segarkan otomatis. */
    function pantau(tampilkan) {
        const tombol = $('#muat-ulang'), kotak = $('#status-data');
        let sibuk = false;
        async function segarkan() {
            if (sibuk) return;
            sibuk = true;
            tombol.classList.add('putar');
            const hasil = await ambil();
            kotak.innerHTML = !hasil.contoh ? '' : hasil.gagal
                ? '<span>Server data belum tersambung. Angka di bawah ini data contoh.</span><button id="coba">Coba lagi</button>'
                : `<span>${KOTAK_CONTOH}</span>`;
            const coba = $('#coba');
            if (coba) coba.onclick = segarkan;
            const jam = new Date().toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Jakarta' });
            $('#diperbarui').textContent = hasil.contoh ? 'Data contoh' : `Diperbarui ${jam} WIB, sumber Yahoo Finance`;
            tampilkan(hasil.data);
            tombol.classList.remove('putar');
            sibuk = false;
        }
        tombol.hidden = false;
        tombol.onclick = segarkan;
        if (Setelan.nilai.otomatis) setInterval(() => { if (!document.hidden) segarkan(); }, 120000);
        segarkan();
    }

    return { pantau };
})();
