import yfinance as yf
from curl_cffi import requests as c_requests

def _get_session():
    session = c_requests.Session(impersonate="chrome110")
    session.headers.update({"User-Agent": "Mozilla/5.0"})
    return session

def get_social_sentiment(ticker: str):
    """
    The 'Degenerate Scanner'. 
    Since Reddit APIs are locked down, we use 'Implied Hype' proxies:
    1. Volume Spikes (Retail Army moving in)
    2. Day Range vs ATR (Volatility Explosion)
    """
    try:
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
        # 1. Get Volume Data
        hist = stock.history(period="5d")
        if len(hist) < 2:
            return {"hype_score": 0, "sentiment": "No Data"}
            
        # Calculate Volume Spike
        avg_vol = hist['Volume'].mean()
        curr_vol = hist['Volume'].iloc[-1]
        vol_ratio = curr_vol / avg_vol if avg_vol > 0 else 0
        
        # Calculate Price Explosion (Close vs Open)
        latest = hist.iloc[-1]
        price_move_pct = abs((latest['Close'] - latest['Open']) / latest['Open']) * 100
        
        # Scoring Logic
        hype_score = 0
        sentiment = "Quiet"
        
        if vol_ratio > 3.0 and price_move_pct > 5.0:
            hype_score = 95
            sentiment = "🚀 MOONING (High Vol + Price Jump)"
        elif vol_ratio > 2.0:
            hype_score = 75
            sentiment = "Trending (Volume Spike)"
        elif price_move_pct > 4.0:
            hype_score = 60
            sentiment = "Volatile (Big Moves)"
        else:
            hype_score = 20
            sentiment = "Normal"
            
        return {
            "hype_score": hype_score,
            "sentiment": sentiment,
            "vol_ratio": round(vol_ratio, 2),
            "price_move_pct": round(price_move_pct, 2)
        }
        
    except Exception as e:
        return {"hype_score": 0, "error": str(e)}