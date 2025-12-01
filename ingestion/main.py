from fastapi import FastAPI
from services.market_data import get_market_data
from services.news_data import get_news_data
import os
import uvicorn

app = FastAPI(title="Finance Ingestion Service")

@app.get("/")
def health_check():
    return {"status": "Ingestion Service Ready"}

@app.get("/fetch/{ticker}")
def fetch_ticker_data(ticker: str):
    """
    Aggregates market data and news for a specific ticker.
    """
    # 1. Get Stock Price & Volatility
    market = get_market_data(ticker)
    
    # 2. Get News Headlines
    news = get_news_data(ticker)
    
    return {
        "ticker": ticker.upper(),
        "market_data": market,
        "news_data": news
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
