import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests

# Hardcoded list of market movers for the MVP Scanner
TOP_TICKERS = [
    "NVDA", "TSLA", "AAPL", "AMD", "MSFT", "GOOGL", "AMZN", "META", "NFLX", "INTC", 
    "COIN", "PLTR", "GME", "AMC", "DIS", "BA", "SPY", "QQQ", "IWM", "VXX"
]

def get_market_movers():
    """Returns the list of stocks to scan."""
    return TOP_TICKERS

def _get_session():
    """
    Creates a session that impersonates a real Chrome browser (JA3 Fingerprint).
    This bypasses Yahoo's 429/Bot detection.
    """
    return c_requests.Session(impersonate="chrome")

def get_options_data(ticker: str):
    """
    Fetches basic options statistics using the secure session.
    """
    try:
        # Pass the custom session to yfinance
        stock = yf.Ticker(ticker, session=_get_session())
        
        # Check if options exist
        if not stock.options:
            return {"status": "No options chain found"}
            
        # Get nearest expiration date
        date = stock.options[0]
        opt = stock.option_chain(date)
        
        calls = opt.calls
        puts = opt.puts
        
        # Calculate Put/Call Ratio (Volume based)
        # Avoid division by zero
        call_vol = calls['volume'].sum() or 1
        put_vol = puts['volume'].sum() or 0
        pc_ratio = round(put_vol / call_vol, 2)
        
        return {
            "expiration": date,
            "put_call_ratio": pc_ratio,
            "total_call_vol": int(call_vol),
            "total_put_vol": int(put_vol),
            "sentiment": "BEARISH" if pc_ratio > 1.0 else "BULLISH"
        }
    except Exception as e:
        # 429 errors often manifest as empty data or JSON decode errors
        return {"error": f"Options fetch failed: {str(e)}"}

def get_market_data(ticker: str):
    """
    Fetches OHLCV data, calculates Volatility, and merges Options Data.
    """
    try:
        # Pass the custom session
        stock = yf.Ticker(ticker, session=_get_session())
        df = stock.history(period="1mo")
        
        if df.empty:
            return {"error": "No data found (Possible 429 Block)"}
        
        # Calculate Volatility (Standard Deviation of Close price)
        volatility = df['Close'].std()
        latest = df.iloc[-1]
        
        # Fetch Options Data
        options = get_options_data(ticker)
        
        return {
            "current_price": round(latest['Close'], 2),
            "volume": int(latest['Volume']),
            "volatility_30d": round(volatility, 2),
            "trend": "UP" if latest['Close'] > df.iloc[0]['Close'] else "DOWN",
            "options_summary": options,
            "history": df.tail(5).to_dict() 
        }
    except Exception as e:
        print(f"Error fetching market data: {e}")
        return {"error": str(e)}
