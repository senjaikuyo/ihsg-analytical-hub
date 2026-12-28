/* Saham yang paling sering disebut di Telegram dan berita. */
(() => {
    async function gambar() {
        let d;
        try {
            const res = await fetch('/api/v1/sebutan');
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            d = await res.json();
        } catch (e) {
            $('#sebutan-ket').textContent = 'Belum bisa dimuat. Pastikan server di laptop menyala.';
            return;
        }
        $('#sebutan-ket').textContent = `24 jam terakhir: ${d.pesan_telegram} pesan Telegram dan ${d.berita} berita. ${d.telegram || ''}`;
        $('#sebutan').hidden = !d.saham.length;
        $('#sebutan').innerHTML = d.saham.map(s => `<a class="baris" href="saham.html?kode=${esc(s.kode)}">
            <span class="g"><span class="hl">${esc(s.kode)}</span><span class="sub">${s.sumber.map(x => `${esc(x.nama)} ${x.jumlah}`).join(', ')}</span></span>
            <span class="r num"><span class="hl">${s.jumlah}</span><span class="foot">sebutan</span></span></a>`).join('');
    }
    gambar();
    setInterval(() => document.hidden || gambar(), 600000);
})();
