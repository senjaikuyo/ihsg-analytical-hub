document.addEventListener('DOMContentLoaded', () => {
    fetchMarketData();
});

const isLocalEnv = window.location.hostname === '127.0.0.1' || window.location.hostname === 'localhost';
const API_URL = isLocalEnv ? 'http://127.0.0.1:5000/api/v1/market/analysis' : '/api/v1/market/analysis';

async function fetchMarketData() {
    updateConnectionStatus('connecting', 'Connecting...');
    try {
        const response = await fetch(API_URL);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        
        // Update UI components
        updateHeroPanel(data);
        updateOHLCV(data);
        updateScoreCards(data.strategy_engine);
        updateConnectionStatus('connected', 'Connected');
        renderIntradayChart(data.chart_data?.intraday || []);
        
    } catch (error) {
        console.error("Failed to fetch data:", error);
        updateConnectionStatus('error', 'Disconnected');
    }
}

function updateConnectionStatus(status, text) {
    const dot = document.getElementById('conn-dot');
    const textEl = document.getElementById('conn-text');
    
    dot.className = 'dot'; // reset
    if (status === 'connected') dot.classList.add('connected');
    if (status === 'error') dot.classList.add('error');
    
    textEl.textContent = text;
}

function formatNumber(num) {
    return new Intl.NumberFormat('id-ID', { maximumFractionDigits: 2 }).format(num);
}

function updateHeroPanel(data) {
    const md = data.market_data;
    
    document.getElementById('last-update').textContent = `Last Update: ${new Date().toLocaleTimeString('id-ID')} WIB`;
    document.getElementById('hero-price').textContent = formatNumber(md.price_current);
    
    const changeBox = document.getElementById('hero-change-box');
    const changePt = document.getElementById('hero-change-pt');
    const changePct = document.getElementById('hero-change-pct');
    
    changePt.textContent = (md.change_point > 0 ? '+' : '') + formatNumber(md.change_point);
    changePct.textContent = `(${md.change_percentage > 0 ? '+' : ''}${formatNumber(md.change_percentage)}%)`;
    
    // Update colors
    changeBox.className = 'change-indicator';
    if(md.change_point > 0) {
        changeBox.classList.add('change-up');
    } else if (md.change_point < 0) {
        changeBox.classList.add('change-down');
    }
}

function updateOHLCV(data) {
    const md = data.market_data;
    document.getElementById('val-open').textContent = formatNumber(md.price_open);
    document.getElementById('val-high').textContent = formatNumber(md.price_high);
    document.getElementById('val-low').textContent = formatNumber(md.price_low);
    document.getElementById('val-prev-close').textContent = formatNumber(md.price_close_prev);
    
    // Volume usually in bill/mill
    let volString = md.volume_traded;
    if (volString > 1000000000) {
        volString = (volString / 1000000000).toFixed(2) + ' B';
    } else if (volString > 1000000) {
        volString = (volString / 1000000).toFixed(2) + ' M';
    }
    document.getElementById('val-volume').textContent = volString;
}

function updateScoreCards(engine) {
    const strategies = ['bsjp', 'daytrade', 'swing'];
    
    strategies.forEach(strat => {
        const item = engine[strat];
        
        const badge = document.getElementById(`badge-${strat}`);
        const scoreNumber = document.getElementById(`score-${strat}`);
        const insight = document.getElementById(`insight-${strat}`);
        
        scoreNumber.textContent = item.score;
        badge.textContent = item.label;
        badge.className = `badge ${item.label}`;
        
        insight.textContent = item.insight_msg;
    });
}

// Render actual intraday chart
function renderIntradayChart(intradayData) {
    const ctx = document.getElementById('ihsgChart').getContext('2d');
    
    // Fallback if no data
    if (!intradayData || intradayData.length === 0) {
        return;
    }

    const labels = intradayData.map(d => d.time);
    const dataPoints = intradayData.map(d => d.price);
    
    // Check if current price is higher than open price to determine color
    const openPrice = dataPoints[0];
    const currentPrice = dataPoints[dataPoints.length - 1];
    const isBullish = currentPrice >= openPrice;
    const lineColor = isBullish ? '#10B981' : '#ef4444';
    
    // Update Subtitle
    document.querySelector('.chart-header .subtitle').textContent = `Menampilkan pergerakan intraday 5 menit interval`;

    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    // Dynamic gradient color
    if (isBullish) {
        gradient.addColorStop(0, 'rgba(16, 185, 129, 0.4)');
        gradient.addColorStop(1, 'rgba(16, 185, 129, 0.0)');
    } else {
        gradient.addColorStop(0, 'rgba(239, 68, 68, 0.4)');
        gradient.addColorStop(1, 'rgba(239, 68, 68, 0.0)');
    }

    // Since we keep fetching, destroy old instance if exists
    if(window.ihsgChartInstance) {
        window.ihsgChartInstance.destroy();
    }

    window.ihsgChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Pergerakan IHSG',
                data: dataPoints,
                borderColor: lineColor,
                backgroundColor: gradient,
                borderWidth: 2,
                pointRadius: 0,
                pointHoverRadius: 5,
                fill: true,
                tension: 0.1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index',
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(18, 18, 18, 0.9)',
                    titleColor: '#a1a1aa',
                    bodyColor: '#ffffff',
                    borderColor: '#2e2e2e',
                    borderWidth: 1,
                    displayColors: false,
                    callbacks: {
                        label: function(context) {
                            return formatNumber(context.parsed.y);
                        }
                    }
                }
            },
            scales: {
                x: { 
                    display: true,
                    grid: { display: false },
                    ticks: { maxTicksLimit: 6, color: '#a1a1aa' }
                },
                y: {
                    display: true,
                    grid: { color: '#2e2e2e', drawBorder: false },
                    ticks: { color: '#a1a1aa' }
                }
            }
        }
    });
}
