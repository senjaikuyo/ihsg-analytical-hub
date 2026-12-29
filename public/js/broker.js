/* Kunci API broker di Setelan. */
(() => {
    const form = $('#kunci-broker'), t = form.querySelector('button');
    async function kirim(rute, isi = {}) {
        const res = await fetch(`/api/v1/broker/${rute}`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(isi) });
        const d = await res.json().catch(() => null);
        if (!res.ok || d === null) throw new Error(d?.pesan || 'Form ini hanya jalan lewat server di laptop.');
        return d;
    }
    const status = async () => {
        try {
            $('#status-broker').textContent = (await kirim('status')).kunci ? 'Kunci sudah tersimpan. Isi lagi hanya untuk menggantinya.' : 'Belum ada kunci. Broker summary belum tampil.';
        } catch (e) { $('#status-broker').textContent = e.message; }
    };
    form.addEventListener('submit', async e => {
        e.preventDefault();
        t.disabled = true;
        $('#salah-broker').textContent = '';
        try { await kirim('kunci', { kunci: form.kunci.value.trim() }); form.reset(); await status(); }
        catch (g) { $('#salah-broker').textContent = g.message; }
        t.disabled = false;
    });
    status();
})();
