import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests
import random
import time

# VIP List - These will ALWAYS be scanned
VIP_TICKERS = [
    "NVDA", "TSLA", "AAPL", "AMD", "MSFT", "GOOGL", "AMZN", "META", "NFLX", "INTC", 
    "COIN", "PLTR", "GME", "AMC", "SPY", "QQQ", "IWM", "VXX"
]

# Fallback if scraping fails completely
FALLBACK_TICKERS = VIP_TICKERS + ["JPM", "XOM", "WMT", "BAC", "PG"]

def _get_session():
    """
    Creates a highly realistic Chrome browser session.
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
    Dynamically fetches the S&P 500 list from stockanalysis.com.
    Prioritizes VIP list + random sample of others.
    """
    url = "https://stockanalysis.com/list/sp-500-stocks/"
    final_list = list(VIP_TICKERS)
    
    try:
        session = _get_session()
        response = session.get(url)
        
        if response.status_code == 200:
            dfs = pd.read_html(response.text)
            if dfs:
                sp500_df = dfs[0]
                # Clean tickers
                scraped = sp500_df['Symbol'].astype(str).str.replace('.', '-', regex=False).tolist()
                
                # Remove VIPs so we don't duplicate
                remaining = [t for t in scraped if t not in final_list]
                random.shuffle(remaining)
                
                # Fill up to 25 slots total
                needed = 25 - len(final_list)
                if needed > 0:
                    final_list += remaining[:needed]
        
        return final_list
        
    except Exception as e:
        print(f"Dynamic Scrape Failed: {e}")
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
        
        # Determine ATM Strike for Strategy
        try:
             # Basic ATM logic: grab the first strike in the chain (often ITM/OTM depending on sort)
             # Better logic: find strike closest to current price. 
             # For MVP speed, we'll grab the middle of the chain if possible, or just the first.
             # Ideally, we'd pass current price in here, but let's keep it simple for now.
             atm_call = opt.calls['strike'].iloc[len(opt.calls)//2] if not opt.calls.empty else 0
             atm_put = opt.puts['strike'].iloc[len(opt.puts)//2] if not opt.puts.empty else 0
        except:
            atm_call = 0
            atm_put = 0

        return {
            "put_call_ratio": pc_ratio,
            "sentiment": "BEARISH" if pc_ratio > 1.0 else "BULLISH",
            "atm_call": atm_call,
            "atm_put": atm_put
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
        
        # Info (Sector, Earnings)
        info = stock.info
        sector = info.get("sector", "Unknown")
        market_cap = info.get("marketCap", 0)
        
        # Earnings Date check
        earnings_alert = "None"
        try:
            if stock.calendar and 'Earnings Date' in stock.calendar:
                earnings_alert = "Upcoming"
        except:
            pass
        
        latest = df.iloc[-1]
        options = get_options_data(ticker)
        
        history_dict = df.reset_index().to_dict(orient='list')
        if 'Date' in history_dict:
            history_dict['Date'] = [str(d) for d in history_dict['Date']]
        
        return {
            "current_price": round(latest['Close'], 2),
            "volume": int(latest['Volume']),
            "sector": sector,
            "market_cap": market_cap,
            "earnings_alert": earnings_alert,
            "options_summary": options,
            "history": history_dict
        }
    except Exception as e:
        return {"error": str(e)}