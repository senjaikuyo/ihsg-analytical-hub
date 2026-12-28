import pandas as pd
import numpy as np

def calculate_sma(df, window):
    return df['Close'].rolling(window=window).mean()

def calculate_rsi(df, window=14):
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_momentum(df, window=3):
    return df['Close'] - df['Close'].shift(window)

def calculate_volume_ratio(df, window=20):
    avg_volume = df['Volume'].rolling(window=window).mean()
    return df['Volume'] / avg_volume

def calculate_intraday_volatility(intraday_df):
    """
    Menghitung fluktuasi tertinggi dalam hari berjalan
    berdasarkan data 5 menit.
    """
    if len(intraday_df) == 0:
        return 0
    # Data intraday berisi beberapa hari; hanya hari terakhir yang dihitung.
    hari_ini = intraday_df.index[-1].date()
    intraday_df = intraday_df[intraday_df.index.date == hari_ini]
    today_high = intraday_df['High'].max()
    today_low = intraday_df['Low'].min()
    today_open = intraday_df['Open'].iloc[0]
    
    if today_open == 0:
         return 0
         
    iv = ((today_high - today_low) / today_open) * 100
    return iv

def append_indicators(daily_df, intraday_df):
    """
    Menghitung dan menggabungkan semua indikator ke dalam DataFrame
    """
    df = daily_df.copy()
    
    # SMA
    df['SMA_5'] = calculate_sma(df, 5)
    df['SMA_20'] = calculate_sma(df, 20)
    df['SMA_50'] = calculate_sma(df, 50)
    
    # RSI
    df['RSI_14'] = calculate_rsi(df, 14)
    
    # Momentum
    df['MOM_3'] = calculate_momentum(df, 3)
    df['MOM_10'] = calculate_momentum(df, 10)
    
    # Volume Ratio
    df['Volume_Ratio'] = calculate_volume_ratio(df, 20)
    
    # Intraday Volatility (diambil dari intraday terbaru, diletakkan di baris terakhir harian)
    iv = calculate_intraday_volatility(intraday_df)
    df['Intraday_Volatility'] = 0.0 # Bawaan 0
    df.iloc[-1, df.columns.get_loc('Intraday_Volatility')] = iv
    
    return df
