/* Ikuti sinkron otomatis server: bila data screener atau asing berganti, muat ulang datanya. */
(() => {
    let cap = null;
    function ganti(nama) {
        return new Promise(selesai => {
            const s = document.createElement('script');
            s.src = `data/${nama}.js?t=${Date.now()}`;
            s.onload = s.onerror = () => { s.remove(); selesai(); };
            document.body.appendChild(s);
        });
    }
    async function cek() {
        if (document.hidden) return;
        try {
            const res = await fetch('/api/v1/status', { cache: 'no-store' });
            if (!res.ok) return;
            const d = await res.json();
            const baru = `${d.diperbarui}|${d.asing}`;
            const versiHalaman = window.SCREENER?.diperbarui;
            const berubah = cap === null ? Boolean(versiHalaman && d.diperbarui && versiHalaman !== d.diperbarui) : baru !== cap;
            cap = baru;
            if (!berubah) return;
            if (window.SCREENER) await ganti('screener');
            if (window.ASING) await ganti('asing');
            document.dispatchEvent(new Event('data-baru'));
        } catch (e) { /* dibuka tanpa server */ }
    }
    addEventListener('load', () => { cek(); setInterval(cek, 60000); });
    document.addEventListener('visibilitychange', cek);
})();
