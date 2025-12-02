import yfinance as yf
import pandas as pd
from curl_cffi import requests as c_requests

def _get_session():
    """
    Creates a highly realistic Chrome browser session to bypass bot detection.
    """
    session = c_requests.Session(impersonate="chrome110")
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
    })
    return session

def get_insider_sentiment(ticker: str):
    """
    Analyzes recent insider transactions (last 6 months) to determine smart money flow.
    Returns: BULLISH, BEARISH, or NEUTRAL based on net shares bought/sold.
    """
    try:
        session = _get_session()
        stock = yf.Ticker(ticker, session=session)
        
        # Fetch insider transactions
        insider = stock.insider_transactions
        
        if insider is None or insider.empty:
            return {"sentiment": "NEUTRAL", "net_shares": 0, "details": "No recent insider data"}
            
        # Analyze the last 20 transactions
        recent = insider.head(20)
        
        net_shares = 0
        buy_count = 0
        sell_count = 0
        
        for index, row in recent.iterrows():
            # 'Text' usually contains "Sale" or "Purchase"
            # 'Shares' is the volume
            text = str(row.get('Text', '')).lower()
            # Handle potential string formatting in Shares column if present
            try:
                shares = int(row.get('Shares', 0))
            except:
                shares = 0
            
            if "purchase" in text or "buy" in text:
                net_shares += shares
                buy_count += 1
            elif "sale" in text or "sell" in text:
                net_shares -= shares
                sell_count += 1
                
        # Simple Sentiment Logic
        if buy_count > sell_count and net_shares > 0:
            sentiment = "BULLISH"
        elif sell_count > buy_count and net_shares < 0:
            sentiment = "BEARISH"
        else:
            sentiment = "NEUTRAL"
            
        return {
            "sentiment": sentiment,
            "net_shares": int(net_shares),
            "details": f"Recent: {buy_count} Buys, {sell_count} Sells"
        }
        
    except Exception as e:
        return {"sentiment": "UNKNOWN", "error": str(e)}
