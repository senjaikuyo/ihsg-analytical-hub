/* Grafik dari widget TradingView. simbol mis. IDX:BBCA atau IDX:COMPOSITE. */
function grafikTradingView(el, simbol, gagal) {
    const gambar = () => {
        el.innerHTML = '<div class="tradingview-widget-container__widget"></div>';
        const s = document.createElement('script');
        s.src = 'https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js';
        s.async = true;
        s.onerror = () => { el.innerHTML = '<p class="sub">Grafik TradingView tidak bisa dimuat. Periksa koneksi internet.</p>'; if (gagal) gagal(); };
        s.textContent = JSON.stringify({
            symbol: simbol, interval: 'D', locale: 'id', timezone: 'Asia/Jakarta',
            theme: document.documentElement.dataset.tema === 'gelap' ? 'dark' : 'light',
            width: '100%', height: el.clientHeight,
            ...(document.documentElement.dataset.tema === 'gelap' ? { backgroundColor: '#1B1B1B', gridColor: '#262626' } : {}), allow_symbol_change: false
        });
        el.appendChild(s);
    };
    new IntersectionObserver((e, p) => {
        if (!e.some(x => x.isIntersecting)) return;
        p.disconnect();
        (window.requestIdleCallback || setTimeout)(gambar, { timeout: 1500 });
    }, { rootMargin: '200px' }).observe(el);
}
