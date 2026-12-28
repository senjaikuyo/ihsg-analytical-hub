/* Halaman Pantauan: saham pilihan, harga terbaru, dan aturan peringatan. */
async function gambar() {
    const semua = Pantauan.semua(), kode = Object.keys(semua).sort();
    $('#kosong').hidden = kode.length > 0;
    const { data, langsung } = await Pantauan.harga();
    $('#diperbarui').textContent = !kode.length ? 'Belum ada saham' : langsung ? `${kode.length} saham, harga dari Yahoo Finance` : `${kode.length} saham, dari data screener tersimpan`;
    $('#daftar').innerHTML = kode.map(k => {
        const s = data[k], a = semua[k];
        const aturan = [a.atas && `di atas ${angka(a.atas, 0)}`, a.bawah && `di bawah ${angka(a.bawah, 0)}`, a.sinyal && `skor ${Pantauan.NAMA_SKOR[a.sinyal]} 70`].filter(Boolean).join(', ');
        return `<div class="baris"><a class="g" href="saham.html?kode=${k}"><span class="hl">${k}</span><span class="sub">${aturan || 'Belum ada peringatan'}</span></a>
            <span class="r num">${s ? `<span class="hl">${angka(s.harga, 0)}</span><span class="foot ${arah(s.persen)}">${bertanda(s.persen)}%</span>` : '<span class="sub">-</span>'}</span>
            <button class="lonceng" data-atur="${k}" aria-label="Atur peringatan ${k}">${ikon('lonceng')}</button>${bintang(k)}</div>`;
    }).join('');
    $('#daftar').hidden = !kode.length;
}

function atur(kode) {
    const a = Pantauan.semua()[kode] || {};
    bukaLembar(`Peringatan ${kode}`, `<form id="aturan">
        <label class="isian">Harga naik sampai<input name="atas" type="number" min="1" inputmode="numeric" value="${a.atas || ''}"></label>
        <label class="isian">Harga turun sampai<input name="bawah" type="number" min="1" inputmode="numeric" value="${a.bawah || ''}"></label>
        <label class="isian">Sinyal skor 70 ke atas<select name="sinyal"><option value="">Tidak ada</option>${Object.entries(Pantauan.NAMA_SKOR).map(([v, n]) => `<option value="${v}"${a.sinyal === v ? ' selected' : ''}>${n}</option>`).join('')}</select></label>
        <button class="tombol tekan">Simpan</button></form>`);
    $('#aturan').onsubmit = e => {
        e.preventDefault();
        const f = new FormData(e.target);
        Pantauan.simpan(kode, { atas: Number(f.get('atas')) || null, bawah: Number(f.get('bawah')) || null, sinyal: f.get('sinyal') });
        $('#lembar').close();
        gambar();
    };
}

$('#daftar').addEventListener('click', e => { const t = e.target.closest('[data-atur]'); if (t) atur(t.dataset.atur); });
$('#tambah').addEventListener('submit', e => {
    e.preventDefault();
    const k = $('#kode').value.trim().toUpperCase();
    if (!/^[A-Z0-9]{4,6}$/.test(k) || (window.SCREENER && !SCREENER.saham.some(s => s.kode === k))) { $('#salah').textContent = 'Kode saham tidak dikenal.'; return; }
    $('#salah').textContent = '';
    if (!Pantauan.ada(k)) Pantauan.simpan(k, {});
    $('#kode').value = '';
    gambar();
});
document.addEventListener('pantauan-berubah', gambar);

/* Notifikasi browser hanya ada di alamat aman (localhost atau https). */
const izin = $('#izin');
if (window.Notification && window.isSecureContext) {
    izin.hidden = Notification.permission !== 'default';
    izin.onclick = async () => { await Notification.requestPermission(); izin.hidden = Notification.permission !== 'default'; };
} else {
    $('#tanpa-notif').hidden = false;
}
gambar();
