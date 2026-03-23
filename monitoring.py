from fastapi import APIRouter
import analysis
import yfinance as yf

router = APIRouter(
    prefix="/market",
    tags=["market"]
)

@router.get("/analyze/{symbol}")
def analyze_single_stock(symbol: str):
    res = analysis.analyze_stock(symbol)
    if not res:
        return {"error": f"No data found for {symbol}"}
    return res

@router.get("/history/{symbol}")
def get_stock_history(symbol: str, period: str = "1mo"):
    # periodos soportados por el frontend: 1d, 5d (1 sem), 1mo, 6mo
    valid_periods = ["1d", "5d", "1mo", "6mo"]
    if period not in valid_periods:
        period = "1mo"
        
    try:
        stock = yf.Ticker(symbol)
        # Intervalos más cortos para intradía
        interval = "5m" if period == "1d" else ("30m" if period == "5d" else "1d")
        df = stock.history(period=period, interval=interval)
        
        if df.empty:
            return {"error": "No hay datos suficientes para este gráfico"}
            
        # Extraer para Chart.js
        dates = df.index.strftime('%Y-%m-%d %H:%M' if period in ["1d", "5d"] else '%Y-%m-%d').tolist()
        prices = df['Close'].round(2).tolist()
        
        return {
            "symbol": symbol.upper(),
            "period": period,
            "dates": dates,
            "prices": prices
        }
    except Exception as e:
        return {"error": str(e)}

@router.get("/news")
def get_market_news(symbol: str = None):
    try:
        # Si se pasa symbol, trae sus noticias; si no, del mercado general (SPY proxy)
        target = symbol if symbol else "SPY"
        ticker = yf.Ticker(target)
        news = ticker.news
        
        formatted_news = []
        for n in news[:5]:
            content = n.get("content", {})
            formatted_news.append({
                "title": content.get("title", ""),
                "publisher": content.get("provider", {}).get("displayName", ""),
                "link": content.get("clickThroughUrl", {}).get("url", ""),
                "providerPublishTime": content.get("pubDate", "")
            })
        return formatted_news
    except Exception as e:
        return {"error": str(e)}

@router.get("/scan")
def scan_opportunities():
    try:
        results = analysis.run_48h_scanner()
        return results
    except Exception as e:
        return {"error": str(e)}
