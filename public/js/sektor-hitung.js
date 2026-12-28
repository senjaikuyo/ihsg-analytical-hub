/* Rata-rata perubahan per sektor, ditimbang nilai transaksi. Dipakai Sektor dan Ringkasan. */
function hitungSektor(saham) {
    const hasil = {};
    for (const s of saham) {
        const x = (hasil[s.sektor || 'Lainnya'] ||= { nama: s.sektor || 'Lainnya', saham: [], nilai: 0, jumlah: 0, naik: 0, turun: 0 });
        x.saham.push(s);
        x.nilai += s.nilai;
        x.jumlah += s.persen * s.nilai;
        if (s.persen > 0) x.naik++;
        if (s.persen < 0) x.turun++;
    }
    return Object.values(hasil).map(x => ({ ...x, persen: x.nilai ? x.jumlah / x.nilai : 0 })).sort((a, b) => b.persen - a.persen);
}
/* Makin besar geraknya, makin pekat warnanya (penuh di 5%). */
const warnaUbin = p => `color-mix(in srgb, var(${p >= 0 ? '--hijau' : '--merah'}) ${p ? Math.round(10 + Math.min(Math.abs(p), 5) * 7) : 0}%, var(--permukaan))`;
