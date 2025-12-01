import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests
import random
import time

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
    Creates a highly realistic Chrome browser session to bypass Yahoo 429 errors.
    """
    # We impersonate Chrome 110 to look like a real user
    session = c_requests.Session(impersonate="chrome110")
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    })
    return session

def get_options_data(ticker: str):
    """
    Fetches basic options statistics using the secure session.
    """
    try:
        # Use the specialized session
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
        # Check if options exist
        if not stock.options:
            return {"status": "No options chain found"}
            
        # Get nearest expiration date
        date = stock.options[0]
        opt = stock.option_chain(date)
        
        calls = opt.calls
        puts = opt.puts
        
        # Calculate Put/Call Ratio (Volume based)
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
        # Return a soft error so the dashboard doesn't crash entirely
        return {"error": f"Options fetch failed: {str(e)}"}

def get_market_data(ticker: str):
    """
    Fetches OHLCV, Volatility, and Options Data.
    """
    try:
        # Random sleep to prevent "Burst" detection from Yahoo
        time.sleep(random.uniform(0.1, 0.5))
        
        # Pass the custom session
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
        # Fetch 1 month of history
        df = stock.history(period="1mo")
        
        if df.empty:
            return {"error": "No data found (Yahoo Blocked Request)"}
        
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
        print(f"Error fetching market data for {ticker}: {e}")
        return {"error": str(e)}
