/* Saham yang paling sering disebut di Telegram dan berita. */
(() => {
    let semua = false, d;
    const persen = x => x === null ? '' : `${x > 0 ? '+' : ''}${x.toFixed(2).replace('.', ',')}%`;

    function daftar() {
        const isi = semua ? d.saham : d.lolos;
        $('#sebutan').hidden = !isi.length;
        $('#sebutan-kosong').hidden = !!isi.length;
        $('#sebutan').innerHTML = isi.map(s => `<div><a class="baris" href="saham.html?kode=${esc(s.kode)}">
            <span class="g"><span class="hl">${esc(s.kode)}</span><span class="sub">${s.waspada ? 'Hati-hati: ada kabar suspensi, UMA, pailit, atau delisting' : s.alasan.length ? s.alasan.map(a => a.jenis).join(', ') : 'Belum ada alasan jelas'}</span></span>
            <span class="r num"><span class="hl ${s.persen > 0 ? 'naik' : s.persen < 0 ? 'turun' : ''}">${persen(s.persen)}</span><span class="foot">${s.jumlah} sebutan</span></span></a>
            <details class="alasan"><summary>Lihat alasan</summary>${s.alasan.map(a => `<p><b>${a.jenis}:</b> ${/^https?:/.test(a.tautan) ? `<a href="${esc(a.tautan)}" target="_blank" rel="noopener">${esc(a.isi)}</a>` : esc(a.isi)}</p>`).join('')}
            ${s.kutipan.map(k => `<blockquote><p>${esc(k.teks)}</p><cite>${esc(k.sumber)}</cite></blockquote>`).join('')}
            <p class="foot">Sumber: ${s.sumber.map(x => `${esc(x.nama)} ${x.jumlah}`).join(', ')}</p></details></div>`).join('');
    }

    $('#sebutan-pilih').addEventListener('click', e => {
        const tombol = e.target.closest('button');
        if (!tombol) return;
        semua = tombol.value === 'semua';
        document.querySelectorAll('#sebutan-pilih button').forEach(b => b.setAttribute('aria-pressed', b === tombol));
        if (d) daftar();
    });

    async function gambar() {
        try {
            const res = await fetch('/api/v1/sebutan');
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            d = await res.json();
        } catch (e) {
            $('#sebutan-ket').textContent = 'Belum bisa dimuat. Pastikan server di laptop menyala.';
            return;
        }
        const publik = d.pesan_publik ? `, ${d.pesan_publik} dari kanal publik` : '';
        $('#sebutan-ket').textContent = `24 jam terakhir: ${d.pesan_telegram} pesan Telegram${publik}, dan ${d.berita} berita. Harga per ${d.harga_per}. ${d.telegram || ''}`;
        daftar();
    }
    gambar();
    setInterval(() => document.hidden || gambar(), 600000);
})();
