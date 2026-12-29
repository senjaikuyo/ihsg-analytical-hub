/* Laptop: grafik TradingView menelan roda mouse untuk zoom, sehingga kolomnya tidak bisa digulir.
   Lapisan bening menutupi grafik sampai diklik, dan terpasang lagi saat kursor keluar. */
(() => {
    const kartu = document.querySelector('.ikut-gulir .kartu-tv');
    if (!kartu) return;
    const tutup = document.createElement('button');
    tutup.type = 'button';
    tutup.className = 'kunci-grafik';
    tutup.setAttribute('aria-label', 'Klik untuk memakai grafik');
    tutup.title = 'Klik untuk zoom dan geser grafik';
    tutup.addEventListener('click', () => { tutup.hidden = true; });
    kartu.addEventListener('mouseleave', () => { tutup.hidden = false; });
    kartu.appendChild(tutup);
    kartu.insertAdjacentHTML('afterend', '<p class="foot petunjuk-grafik">Klik grafik untuk zoom atau geser. Sebelum diklik, roda mouse menggulir kolom ini.</p>');
})();
