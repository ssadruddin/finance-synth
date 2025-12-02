from fastapi import FastAPI
from services.market_data import get_market_data, get_market_movers
from services.news_data import get_news_data
from services.insider_data import get_insider_sentiment
import os
import uvicorn

app = FastAPI(title="Finance Ingestion Service")

@app.get("/")
def health_check():
    return {"status": "Ingestion Service Ready"}

@app.get("/market-movers")
def get_movers():
    """Returns the list of top stocks to scan."""
    return {"tickers": get_market_movers()}

@app.get("/fetch/{ticker}")
def fetch_ticker_data(ticker: str):
    """
    Aggregates market data, options, news, and insider activity for a specific ticker.
    """
    # 1. Get Stock Price, Volatility & Options
    market = get_market_data(ticker)
    
    # 2. Get News Headlines
    news = get_news_data(ticker)
    
    # 3. Get Insider Sentiment
    insider = get_insider_sentiment(ticker)
    
    return {
        "ticker": ticker.upper(),
        "market_data": market,
        "news_data": news,
        "insider_data": insider
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
