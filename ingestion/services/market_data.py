import yfinance as yf
import pandas as pd

def get_market_data(ticker: str):
    """
    Fetches OHLCV data and calculates basic technicals.
    """
    try:
        # Fetch data for the last 1 month
        stock = yf.Ticker(ticker)
        df = stock.history(period="1mo")
        
        if df.empty:
            return {"error": "No data found"}
        
        # Calculate Volatility (Standard Deviation of Close price)
        volatility = df['Close'].std()
        
        # Get latest price and volume
        latest = df.iloc[-1]
        
        return {
            "current_price": round(latest['Close'], 2),
            "volume": int(latest['Volume']),
            "volatility_30d": round(volatility, 2),
            "trend": "UP" if latest['Close'] > df.iloc[0]['Close'] else "DOWN",
            "history": df.tail(5).to_dict() # Return last 5 days for context
        }
    except Exception as e:
        print(f"Error fetching market data: {e}")
        return {"error": str(e)}
