import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests

def _get_session():
    """
    Creates a stealth session for fetching macro data.
    """
    session = c_requests.Session(impersonate="chrome110")
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36"
    })
    return session

def get_macro_climate():
    """
    Fetches the 'Weather Report' for the market.
    1. 10-Year Treasury Yield (^TNX) - If UP, Tech hurts.
    2. VIX (^VIX) - The Fear Gauge.
    3. Dollar Index (DX-Y.NYB) - Global Liquidity.
    """
    try:
        tickers = ["^TNX", "^VIX", "DX-Y.NYB"]
        session = _get_session()
        
        # Fetch 5 days to determine trend
        data = yf.download(tickers, period="5d", progress=False, session=session)['Close']
        
        if len(data) < 2: return {"status": "Data unavailable"}
        
        latest = data.iloc[-1]
        prev = data.iloc[0]
        
        # Calculate Yield Trend
        tnx_change = float(latest.get('^TNX', 0)) - float(prev.get('^TNX', 0))
        
        # Determine Regime
        regime = "NEUTRAL"
        vix = float(latest.get('^VIX', 0))
        
        if vix > 20: regime = "FEAR (Risk Off)"
        elif vix < 15: regime = "GREED (Risk On)"
        
        return {
            "10y_yield": round(float(latest.get('^TNX', 0)), 2),
            "yield_trend": "RISING" if tnx_change > 0.1 else "FALLING" if tnx_change < -0.1 else "FLAT",
            "vix": round(vix, 2),
            "market_regime": regime
        }
    except Exception as e:
        return {"error": str(e)}

def get_sector_rotation():
    """
    Scans major Sector ETFs to see where money is flowing (1 Month Performance).
    """
    sectors = {
        "XLK": "Technology",
        "XLE": "Energy",
        "XLF": "Financials",
        "XLV": "Healthcare",
        "XLI": "Industrials",
        "XLP": "Staples",
        "XLY": "Discretionary",
        "XLB": "Materials",
        "XLU": "Utilities",
        "XLRE": "Real Estate"
    }
    
    try:
        session = _get_session()
        tickers = list(sectors.keys())
        data = yf.download(tickers, period="1mo", progress=False, session=session)['Close']
        
        if data.empty: return []

        start = data.iloc[0]
        end = data.iloc[-1]
        
        results = []
        for ticker, name in sectors.items():
            # Calculate % change
            try:
                change = ((end[ticker] - start[ticker]) / start[ticker]) * 100
                results.append({
                    "sector": name,
                    "ticker": ticker,
                    "perf_1mo": round(change, 2)
                })
            except:
                continue
            
        # Sort by performance (Best to Worst)
        return sorted(results, key=lambda x: x['perf_1mo'], reverse=True)
        
    except Exception as e:
        print(f"Sector Error: {e}")
        return []