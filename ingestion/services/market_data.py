import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests
import random
import time
import numpy as np

# VIP List
VIP_TICKERS = [
    "NVDA", "TSLA", "AAPL", "AMD", "MSFT", "GOOGL", "AMZN", "META", "NFLX", "INTC", 
    "COIN", "PLTR", "GME", "AMC", "SPY", "QQQ", "IWM", "VXX"
]

FALLBACK_TICKERS = VIP_TICKERS + ["JPM", "XOM", "WMT", "BAC", "PG"]

def _get_session():
    session = c_requests.Session(impersonate="chrome110")
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
    })
    return session

def get_market_movers():
    url = "https://stockanalysis.com/list/sp-500-stocks/"
    final_list = list(VIP_TICKERS)
    try:
        session = _get_session()
        response = session.get(url)
        if response.status_code == 200:
            dfs = pd.read_html(response.text)
            if dfs:
                sp500_df = dfs[0]
                scraped = sp500_df['Symbol'].astype(str).str.replace('.', '-', regex=False).tolist()
                remaining = [t for t in scraped if t not in final_list]
                random.shuffle(remaining)
                
                needed = 25 - len(final_list)
                if needed > 0:
                    final_list += remaining[:needed]
        return final_list
    except:
        return FALLBACK_TICKERS

def get_options_data(stock, current_price):
    """
    Fetches Put/Call Ratio AND nearest ATM strikes for strategy generation.
    """
    try:
        if not stock.options: return {"status": "No options"}
        
        # Get nearest expiration
        expiry = stock.options[0]
        chain = stock.option_chain(expiry)
        
        calls = chain.calls
        puts = chain.puts
        
        # Calculate Volume Ratio
        c_vol = calls['volume'].sum() or 1
        p_vol = puts['volume'].sum() or 0
        ratio = round(p_vol / c_vol, 2)
        
        # Find ATM Strikes (Strike closest to current price)
        # We look for the absolute difference between strike and price
        calls['dist'] = abs(calls['strike'] - current_price)
        puts['dist'] = abs(puts['strike'] - current_price)
        
        atm_call = calls.loc[calls['dist'].idxmin()]['strike']
        atm_put = puts.loc[puts['dist'].idxmin()]['strike']
        
        return {
            "expiry": expiry,
            "pc_ratio": ratio,
            "atm_call_strike": atm_call,
            "atm_put_strike": atm_put,
            "sentiment": "BEARISH" if ratio > 1.0 else "BULLISH"
        }
    except Exception as e:
        return {"error": str(e)}

def get_market_data(ticker: str):
    try:
        time.sleep(random.uniform(0.1, 0.3))
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
        # Fetch History
        df = stock.history(period="6mo")
        if df.empty: return {"error": "No data found"}
        
        latest = df.iloc[-1]
        current_price = latest['Close']
        
        # Get Options with Strikes
        options = get_options_data(stock, current_price)
        
        # Clean History for JSON
        hist_dict = df.reset_index().to_dict(orient='list')
        # Ensure dates are strings (fix for Prophet NULL issue)
        for key in hist_dict:
            if 'Date' in key or 'index' in key:
                hist_dict[key] = [str(x) for x in hist_dict[key]]
        
        return {
            "current_price": round(current_price, 2),
            "volume": int(latest['Volume']),
            "sector": stock.info.get("sector", "Unknown"),
            "market_cap": stock.info.get("marketCap", 0),
            "options_summary": options,
            "history": hist_dict
        }
    except Exception as e:
        return {"error": str(e)}
