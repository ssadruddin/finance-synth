import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests
import random
import time

# Expanded "Whole Market Proxy" (Top 50 S&P Stocks + Meme + Tech)
TOP_TICKERS = [
    "AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA", "BRK-B", "LLY", "AVGO",
    "JPM", "XOM", "UNH", "V", "PG", "MA", "JNJ", "HD", "MRK", "COST",
    "ABBV", "CVX", "CRM", "BAC", "WMT", "AMD", "ACN", "LIN", "PEP", "TMO",
    "MCD", "DIS", "CSCO", "ABT", "INTC", "INTU", "VZ", "CMCSA", "AMGN", "PFE",
    "IBM", "PM", "QCOM", "NEE", "TXN", "SPY", "QQQ", "IWM", "GME", "AMC"
]

def get_market_movers():
    """Returns the list of stocks to scan."""
    return TOP_TICKERS

def _get_session():
    """
    Creates a highly realistic Chrome browser session to bypass bot detection.
    """
    session = c_requests.Session(impersonate="chrome110")
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
    })
    return session

def get_options_data(ticker: str):
    """
    Fetches basic options statistics using the secure session.
    """
    try:
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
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
        return {"error": f"Options fetch failed: {str(e)}"}

def get_market_data(ticker: str):
    """
    Fetches OHLCV data (6 months for Prophet), Volatility, and Options Data.
    """
    try:
        # Random sleep to prevent "Burst" detection from Yahoo
        time.sleep(random.uniform(0.1, 0.3))
        
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
        # Fetch 6 months of history for Prophet forecasting
        df = stock.history(period="6mo")
        
        if df.empty:
            return {"error": "No data found (Yahoo Blocked Request)"}
        
        volatility = df['Close'].std()
        latest = df.iloc[-1]
        
        # Fetch Options Data
        options = get_options_data(ticker)
        
        # Format history for JSON transfer (Date as string)
        # Reset index to make Date a column, then convert to dict
        history_dict = df.reset_index().to_dict(orient='list')
        # Convert Timestamps to strings for JSON serialization
        if 'Date' in history_dict:
            history_dict['Date'] = [str(d) for d in history_dict['Date']]
        
        return {
            "current_price": round(latest['Close'], 2),
            "volume": int(latest['Volume']),
            "volatility_30d": round(volatility, 2),
            "trend": "UP" if latest['Close'] > df.iloc[0]['Close'] else "DOWN",
            "options_summary": options,
            "history": history_dict # Passing full history for Prophet
        }
    except Exception as e:
        print(f"Error fetching market data for {ticker}: {e}")
        return {"error": str(e)}
