import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

def fetch_ihsg_data():
    """
    Mengambil data harian dan 5-menit IHSG untuk kalkulasi indikator
    """
    from core_engine import riwayat, sumber_tv
    try:
        if sumber_tv.aktif():
            return sumber_tv.ihsg(riwayat.baca()["saham"])
        # Menarik data harian selama 3 bulan
        daily_df = yf.download('^JKSE', period='3mo', interval='1d', progress=False)
        
        # Menarik data intraday (5 menit) hari ini atau yang tersegar
        intraday_df = yf.download('^JKSE', period='5d', interval='5m', progress=False)
        
        # Jika multi-index karena versi yfinance baru, bersihkan
        if isinstance(daily_df.columns, pd.MultiIndex):
            daily_df.columns = daily_df.columns.droplevel(1)
        if isinstance(intraday_df.columns, pd.MultiIndex):
            intraday_df.columns = intraday_df.columns.droplevel(1)

        # Yahoo sering melaporkan volume 0 untuk indeks (semua bar 5 menit, dan bar
        # harian terbaru). Yang dibuang hanya baris tanpa harga atau tanpa perdagangan.
        intraday_df = intraday_df.dropna(subset=['Close'])
        # Setelah tengah malam Yahoo kadang mengosongkan atau menghilangkan hari terakhir
        # di data harian: susun baris itu dari data 5 menit.
        for waktu, bar in intraday_df.groupby(intraday_df.index.date):
            hari = pd.Timestamp(waktu)
            ada = hari in daily_df.index
            if (ada and pd.isna(daily_df.at[hari, 'Close'])) or (not ada and hari > daily_df.index[-1]):
                daily_df.loc[hari, ['Open', 'High', 'Low', 'Close', 'Volume']] = [
                    bar['Open'].iloc[0], bar['High'].max(), bar['Low'].min(), bar['Close'].iloc[-1], bar['Volume'].sum()]
        daily_df = daily_df.dropna(subset=['Close'])
        daily_df = daily_df[(daily_df['Volume'] > 0) | (daily_df['High'] > daily_df['Low'])]
        
        # Forward fill untuk data hilang kecil
        daily_df = daily_df.ffill()
        
        if len(daily_df) < 50:
            raise ValueError("Data historis tidak mencukupi untuk menghitung MA50")

        return daily_df, intraday_df

    except Exception as e:
        print(f"Error fetching data: {e}")
        return None, None
