import yfinance as yf
import pandas as pd
import ta
import logging

logger = logging.getLogger(__name__)

def fetch_stock_data(symbol: str, period="5d", interval="15m"):
    """
    Day trading profile: Obtener datos en temporalidades cortas (15 mins)
    """
    try:
        stock = yf.Ticker(symbol)
        df = stock.history(period=period, interval=interval)
        if df.empty:
            return None
        return df
    except Exception as e:
        logger.error(f"Error fetching data for {symbol}: {e}")
        return None

def analyze_stock(symbol: str):
    df = fetch_stock_data(symbol)
    if df is None or len(df) < 50:
        return {"symbol": symbol, "signal": "HOLD", "reason": "Datos insuficientes"}

    # Indicadores Técnicos
    # RSI
    df['rsi'] = ta.momentum.RSIIndicator(df['Close'], window=14).rsi()
    # MACD
    macd = ta.trend.MACD(df['Close'])
    df['macd'] = macd.macd()
    df['macd_signal'] = macd.macd_signal()
    # EMA
    df['ema_9'] = ta.trend.EMAIndicator(df['Close'], window=9).ema_indicator()
    df['ema_21'] = ta.trend.EMAIndicator(df['Close'], window=21).ema_indicator()

    last_row = df.iloc[-1]
    prev_row = df.iloc[-2]

    current_price = last_row['Close']
    rsi = last_row['rsi']
    
    signal = "HOLD"
    reason = "Sin tendencia clara o en consolidación."

    # Lógica agresiva (Day Trading)
    # Compras
    if rsi < 35 and last_row['macd'] > last_row['macd_signal'] and prev_row['macd'] <= prev_row['macd_signal']:
        signal = "BUY"
        reason = "RSI en sobreventa con cruce alcista de MACD"
    elif last_row['ema_9'] > last_row['ema_21'] and prev_row['ema_9'] <= prev_row['ema_21'] and rsi < 60:
        signal = "BUY"
        reason = "Cruce alcista: EMA 9 supera EMA 21"
            
    # Ventas
    elif rsi > 70 and last_row['macd'] < last_row['macd_signal'] and prev_row['macd'] >= prev_row['macd_signal']:
        signal = "SELL"
        reason = "RSI en sobrecompra con cruce bajista de MACD"
    elif last_row['ema_9'] < last_row['ema_21'] and prev_row['ema_9'] >= prev_row['ema_21']:
        signal = "SELL"
        reason = "Cruce bajista: EMA 9 por debajo de EMA 21"

    return {
        "symbol": symbol,
        "current_price": round(current_price, 2) if not pd.isna(current_price) else 0.0,
        "rsi": round(rsi, 2) if not pd.isna(rsi) else None,
        "signal": signal,
        "reason": reason,
        "timestamp": str(last_row.name)
    }

def run_48h_scanner():
    """ Escanea acciones buscando un objetivo de +3.3% en 48 horas """
    symbols = ['AAPL', 'MSFT', 'NVDA', 'TSLA', 'AMD', 'AMZN', 'META', 'GOOGL', 'CRWD', 'PLTR', 'NFLX', 'SMCI', 'COIN', 'UBER', 'PYPL']
    recommendations = []
    
    for sym in symbols:
        try:
            stock = yf.Ticker(sym)
            df = stock.history(period="1mo", interval="1d")
            if df.empty or len(df) < 14:
                continue
                
            # Calcular ATR (Average True Range) para volatilidad
            df['high_low'] = df['High'] - df['Low']
            df['high_close'] = (df['High'] - df['Close'].shift()).abs()
            df['low_close'] = (df['Low'] - df['Close'].shift()).abs()
            df['tr'] = df[['high_low', 'high_close', 'low_close']].max(axis=1)
            df['atr'] = df['tr'].rolling(window=14).mean()
            
            # RSI y MACD
            df['rsi'] = ta.momentum.RSIIndicator(df['Close'], window=14).rsi()
            macd = ta.trend.MACD(df['Close'])
            df['macd'] = macd.macd()
            df['macd_signal'] = macd.macd_signal()
            
            last = df.iloc[-1]
            prev = df.iloc[-2]
            
            # Requiere volatilidad > 2% del precio
            atr_pct = (last['atr'] / last['Close']) * 100
            
            # Criterio agresivo: reversión de RSI, cruce MACD
            if atr_pct > 2.0 and last['rsi'] > prev['rsi'] and last['macd'] > last['macd_signal'] and last['rsi'] < 60:
                recommendations.append({
                    "symbol": sym,
                    "current_price": round(last['Close'], 2),
                    "target_price": round(last['Close'] * 1.033, 2), # 3.3% target
                    "atr_volatility": round(atr_pct, 2),
                    "reason": f"Alta volatilidad ({round(atr_pct, 1)}%) y momentum positivo. RSI={round(last['rsi'], 1)}"
                })
                
                if len(recommendations) >= 5:
                    break
        except Exception as e:
            logger.error(f"Error escaneando {sym}: {e}")
            
    return recommendations
