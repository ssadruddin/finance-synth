import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests
import random
import time

# Fallback list if dynamic scrape fails
FALLBACK_TICKERS = [
    "AAPL", "MSFT", "NVDA", "GOOGL", "AMZN", "META", "TSLA", "BRK-B", "LLY", "AVGO",
    "JPM", "XOM", "UNH", "V", "PG", "MA", "JNJ", "HD", "MRK", "COST", "ABBV", "CVX", "CRM", "BAC", "WMT"
]

def _get_session():
    """
    Creates a highly realistic Chrome browser session to bypass bot detection.
    """
    session = c_requests.Session(impersonate="chrome110")
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    })
    return session

def get_market_movers():
    """
    Dynamically fetches the S&P 500 list from stockanalysis.com using a stealth browser session.
    Returns a random sample of 25 tickers to ensure fresh variety on every scan.
    """
    url = "https://stockanalysis.com/list/sp-500-stocks/"
    
    try:
        # 1. Use the stealth session to fetch the HTML (bypasses Cloudflare/403s)
        session = _get_session()
        response = session.get(url)
        
        if response.status_code != 200:
            print(f"Scrape Failed: Status {response.status_code}")
            return FALLBACK_TICKERS

        # 2. Parse the HTML table
        # stockanalysis.com usually has one main table with 'Symbol' column
        dfs = pd.read_html(response.text)
        
        if not dfs:
            print("No tables found in response")
            return FALLBACK_TICKERS
            
        sp500_df = dfs[0]
        
        # Clean tickers (remove dots for yfinance, e.g. BRK.B -> BRK-B)
        tickers = sp500_df['Symbol'].astype(str).str.replace('.', '-', regex=False).tolist()
        
        # Add high-volatility spice
        spice = ["GME", "AMC", "PLTR", "COIN", "MSTR", "VXX", "UVXY"]
        full_list = list(set(tickers + spice))
        
        # Randomize and pick 25
        random.shuffle(full_list)
        return full_list[:25]
        
    except Exception as e:
        print(f"Dynamic Scrape Failed: {e}. Using Fallback.")
        return FALLBACK_TICKERS

def get_options_data(ticker: str):
    try:
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        if not stock.options: return {"status": "No options"}
        
        opt = stock.option_chain(stock.options[0])
        call_vol = opt.calls['volume'].sum() or 1
        put_vol = opt.puts['volume'].sum() or 0
        pc_ratio = round(put_vol / call_vol, 2)
        
        return {
            "put_call_ratio": pc_ratio,
            "sentiment": "BEARISH" if pc_ratio > 1.0 else "BULLISH"
        }
    except:
        return {"status": "Options fetch failed"}

def get_market_data(ticker: str):
    try:
        time.sleep(random.uniform(0.1, 0.3))
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
        df = stock.history(period="6mo")
        if df.empty: return {"error": "No data found"}
        
        latest = df.iloc[-1]
        options = get_options_data(ticker)
        
        history_dict = df.reset_index().to_dict(orient='list')
        if 'Date' in history_dict:
            history_dict['Date'] = [str(d) for d in history_dict['Date']]
        
        return {
            "current_price": round(latest['Close'], 2),
            "volume": int(latest['Volume']),
            "options_summary": options,
            "history": history_dict
        }
    except Exception as e:
        return {"error": str(e)}
