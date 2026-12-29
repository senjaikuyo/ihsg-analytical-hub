from flask import Flask, jsonify
from flask_cors import CORS
from datetime import datetime

# Import local modules
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core_engine.fetcher import fetch_ihsg_data
from core_engine.indicators import append_indicators
from core_engine.strategy import analyze_strategy
from api.saham import bp as rute_saham
from api.pasar import bp as rute_pasar

app = Flask(__name__)
if os.environ.get("LOGIN_WAJIB") != "1":  # server publik: halaman dan API satu alamat, tidak perlu CORS
    CORS(app)  # Buka CORS agar frontend HTML murni bisa hit API
app.register_blueprint(rute_saham)
app.register_blueprint(rute_pasar)

# Simple memory cache untuk mencegah YFinance IP Banning
cache = {
    "timestamp": None,
    "data": None
}
CACHE_TIMEOUT = 120 # detik

@app.route('/api/v1/market/analysis', methods=['GET'])
def get_analysis():
    global cache
    
    # Cek cache
    now = datetime.now()
    if cache['data'] and cache['timestamp']:
        if (now - cache['timestamp']).total_seconds() < CACHE_TIMEOUT:
            return jsonify(cache['data'])
            
    # Ambil data
    daily_df, intraday_df = fetch_ihsg_data()
    
    if daily_df is None or intraday_df is None:
        return jsonify({
            "meta": {"status": "error", "message": "Gagal mengambil data dari provider"}
        }), 503
        
    try:
        # Kalkulasi
        processed_df = append_indicators(daily_df, intraday_df)
        strategy_res = analyze_strategy(processed_df, indeks=True)
        
        # Susun payload JSON
        latest = processed_df.iloc[-1]
        prev = processed_df.iloc[-2]
        change_pt = latest['Close'] - prev['Close']
        change_pct = (change_pt / prev['Close']) * 100
        
        # Extract intraday timeseries for Chart.js
        intraday_chart_data = []
        if intraday_df is not None and not intraday_df.empty:
            for index, row in intraday_df.iterrows():
                intraday_chart_data.append({
                    "time": index.strftime("%H:%M"),
                    "price": round(row['Close'], 2)
                })
        
        response_payload = {
          "meta": {
            "symbol": "^JKSE",
            "name": "IHSG (Indeks Harga Saham Gabungan)",
            "timestamp": now.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "data_source": "Yahoo Finance (yfinance)",
            "status": "connected"
          },
          "market_data": {
            "price_current": round(latest['Close'], 2),
            "price_open": round(latest['Open'], 2),
            "price_high": round(latest['High'], 2),
            "price_low": round(latest['Low'], 2),
            "price_close_prev": round(prev['Close'], 2),
            "volume_traded": int(latest['Volume']),
            "change_point": round(change_pt, 2),
            "change_percentage": round(change_pct, 2)
          },
          "metrics": {
            "sma": {
                "sma_5": round(latest['SMA_5'], 2),
                "sma_20": round(latest['SMA_20'], 2),
                "sma_50": round(latest['SMA_50'], 2)
            },
            "oscillator": {
                "rsi_14": round(latest['RSI_14'], 2),
                "momentum_3": round(latest['MOM_3'], 2),
                "momentum_10": round(latest['MOM_10'], 2)
            },
            "volatility": {
                "volume_ratio": round(latest['Volume_Ratio'], 2),
                "intraday_range_pct": round(latest['Intraday_Volatility'], 2)
            }
          },
          "strategy_engine": strategy_res,
          "chart_data": {
              "intraday": intraday_chart_data
          }
        }
        
        # Save to cache
        cache['data'] = response_payload
        cache['timestamp'] = now
        
        return jsonify(response_payload)
        
    except Exception as e:
        return jsonify({
            "meta": {"status": "error", "message": str(e)}
        }), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
