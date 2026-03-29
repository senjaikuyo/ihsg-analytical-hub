def eval_bsjp(latest):
    score = 0
    if latest['Close'] > latest['SMA_5']:
        score += 20
    if 50 <= latest['RSI_14'] <= 65:
        score += 25
    if latest['MOM_3'] > 0:
        score += 20
    if latest['Volume_Ratio'] > 1.2:
        score += 25
    if latest['Close'] > latest['Open']:
        score += 10
    
    return prepare_result(score, 
        insight_kuat="Momentum sore valid, volume break resistance rata-rata.",
        insight_netral="Momentum tertahan, butuh konfirmasi lanjutan.",
        insight_lemah="Kondisi kurang bertenaga di akhir sesi.")

def eval_daytrade(latest):
    score = 0
    if latest['Intraday_Volatility'] > 0.8:
        score += 25
    if latest['Close'] > latest['SMA_5']:
        score += 20
    if latest['Volume_Ratio'] > 1.0:
        score += 25
    if 40 < latest['RSI_14'] < 70:
        score += 15
    if latest['Close'] > latest['Open']: # Asumsi last price bertahan di atas open
        score += 15
        
    return prepare_result(score,
        insight_kuat="Sangat volatil dan likuid, cocok untuk fast-trade.",
        insight_netral="Gerak terpantau stabil, hindari agresivitas tinggi.",
        insight_lemah="Market sedang landai atau sideways sempit.")

def eval_swing(latest):
    score = 0
    if latest['SMA_5'] > latest['SMA_20']:
        score += 25
    if latest['SMA_20'] > latest['SMA_50']:
        score += 20
    if latest['Close'] > latest['SMA_20']:
        score += 20
    if 50 <= latest['RSI_14'] <= 70:
        score += 15
    if latest['MOM_10'] > 0:
        score += 20
        
    return prepare_result(score,
        insight_kuat="Struktur tren sehat, ideal untuk ditunggangi bbrp hari.",
        insight_netral="Tren mulai konsolidasi, perhatikan support terdekat.",
        insight_lemah="Kondisi bearish mendominasi, high risk.")

def prepare_result(score, insight_kuat, insight_netral, insight_lemah):
    if score >= 70:
        status, color, insight = "Kuat", "green", insight_kuat
    elif score >= 40:
        status, color, insight = "Netral", "yellow", insight_netral
    else:
        status, color, insight = "Lemah", "red", insight_lemah
        
    return {
        "score": score,
        "label": status,
        "color": color,
        "insight_msg": insight
    }

def analyze_strategy(df):
    """
    Eksekusi semua strategi berdasarkan baris data paling mutakhir
    """
    latest = df.iloc[-1]
    
    return {
        "bsjp": eval_bsjp(latest),
        "daytrade": eval_daytrade(latest),
        "swing": eval_swing(latest)
    }
