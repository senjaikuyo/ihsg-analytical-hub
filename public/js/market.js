/* Ambil analisis IHSG dari API; kalau gagal, jatuh ke data contoh. */
const Pasar = (() => {
    const lokal = ['localhost', '127.0.0.1', ''].includes(location.hostname);
    const API = lokal ? 'http://127.0.0.1:5000/api/v1/market/analysis' : '/api/v1/market/analysis';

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

    /* API mengirim 5 hari tanpa tanggal; hari baru ditandai jam yang mundur. */
    function sesi(intraday) {
        return intraday.reduce((hari, t, i) => {
            if (!i || t.time <= intraday[i - 1].time) hari.push([]);
            hari[hari.length - 1].push({ label: t.time, nilai: t.price });
            return hari;
        }, []);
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

    return { pantau, sesi };
})();
