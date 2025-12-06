import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests
import random
import time
from datetime import datetime, timedelta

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
    try:
        if not stock.options: return {"status": "No options"}
        expiry = stock.options[0]
        chain = stock.option_chain(expiry)
        calls = chain.calls
        puts = chain.puts
        c_vol = calls['volume'].sum() or 1
        p_vol = puts['volume'].sum() or 0
        ratio = round(p_vol / c_vol, 2)
        
        try:
            # Find ATM strikes
            calls['dist'] = abs(calls['strike'] - current_price)
            puts['dist'] = abs(puts['strike'] - current_price)
            atm_call = calls.loc[calls['dist'].idxmin()]['strike']
            atm_put = puts.loc[puts['dist'].idxmin()]['strike']
        except:
            atm_call = 0
            atm_put = 0
            
        return {
            "expiry": expiry,
            "pc_ratio": ratio,
            "atm_call": atm_call,
            "atm_put": atm_put,
            "sentiment": "BEARISH" if ratio > 1.0 else "BULLISH"
        }
    except Exception as e:
        return {"error": str(e)}

def get_events(stock):
    """
    Fetches Splits and Earnings (Past 2 Qtrs, Next 2 Qtrs).
    """
    try:
        # 1. Splits
        splits = stock.splits
        recent_splits = []
        if not splits.empty:
            # Get splits from last 2 years
            cutoff = pd.Timestamp.now() - pd.Timedelta(days=730)
            recent = splits[splits.index > cutoff]
            for date, ratio in recent.items():
                recent_splits.append(f"{date.strftime('%Y-%m-%d')}: {ratio}:1")

        # 2. Earnings Dates
        earnings_data = []
        try:
            # earnings_dates usually contains a DataFrame with 'EPS Estimate' and 'Reported EPS'
            # Index is Timestamp
            ed = stock.earnings_dates
            if ed is not None and not ed.empty:
                now = pd.Timestamp.now()
                # Past (Last 2)
                past = ed[ed.index < now].head(2)
                # Future (Next 2)
                future = ed[ed.index > now].tail(2) # yfinance sorts desc usually, verify sort
                
                # Combine and sort
                combined = pd.concat([past, future]).sort_index()
                
                for date, row in combined.iterrows():
                    est = row.get('EPS Estimate', 'N/A')
                    rept = row.get('Reported EPS', 'N/A')
                    earnings_data.append({
                        "date": date.strftime('%Y-%m-%d'),
                        "estimate": str(est),
                        "reported": str(rept),
                        "type": "Past" if date < now else "Future"
                    })
        except:
            pass

        return {
            "splits": recent_splits if recent_splits else ["No recent splits"],
            "earnings": earnings_data if earnings_data else []
        }
    except Exception as e:
        return {"error": str(e)}

def get_market_data(ticker: str):
    try:
        time.sleep(random.uniform(0.1, 0.3))
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
        df = stock.history(period="6mo")
        if df.empty: return {"error": "No data found"}
        
        latest = df.iloc[-1]
        options = get_options_data(stock, latest['Close'])
        events = get_events(stock)
        
        # Clean history
        hist_dict = df.reset_index().to_dict(orient='list')
        for k in hist_dict:
            if 'Date' in k or 'index' in k:
                hist_dict[k] = [str(x) for x in hist_dict[k]]
        
        return {
            "current_price": round(latest['Close'], 2),
            "volume": int(latest['Volume']),
            "sector": stock.info.get("sector", "Unknown"),
            "market_cap": stock.info.get("marketCap", 0),
            "options_summary": options,
            "events": events,
            "history": hist_dict
        }
    except Exception as e:
        return {"error": str(e)}