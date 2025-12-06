from fastapi import FastAPI
from services.market_data import get_market_data, get_market_movers
from services.news_data import get_news_data
from services.insider_data import get_insider_sentiment
from services.macro_data import get_macro_climate, get_sector_rotation
from services.political_data import get_political_activity
from services.social_data import get_social_sentiment
import os
import uvicorn

app = FastAPI(title="Finance Ingestion Service")

@app.get("/")
def health_check(): return {"status": "Ingestion Service Ready"}

@app.get("/market-movers")
def get_movers(): return {"tickers": get_market_movers()}

@app.get("/macro")
def get_macro():
    return {"climate": get_macro_climate(), "sectors": get_sector_rotation()}

@app.get("/fetch/{ticker}")
def fetch_ticker_data(ticker: str):
    return {
        "ticker": ticker.upper(),
        "market_data": get_market_data(ticker),
        "news_data": get_news_data(ticker),
        "insider_data": get_insider_sentiment(ticker),
        "political_data": get_political_activity(ticker),
        "social_data": get_social_sentiment(ticker)
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)