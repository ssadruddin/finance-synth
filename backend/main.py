from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from services.synthesis import generate_synthesis
import os
import requests
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Optional

app = FastAPI(title="Finance Synth Brain")

INGESTION_URL = os.getenv("INGESTION_URL", "https://finance-ingestion-1014670225936.us-east1.run.app")

class AnalyzeRequest(BaseModel):
    ticker: str

@app.get("/")
def health_check():
    return {"status": "Brain is pulsing", "ingestion_url": INGESTION_URL}

def _analyze_single_ticker_helper(ticker: str):
    """
    Helper function to be run in a thread for batch processing.
    """
    try:
        # 1. Fetch Data
        ingest_resp = requests.get(f"{INGESTION_URL}/fetch/{ticker}", timeout=30)
        if ingest_resp.status_code != 200:
            return None
        
        real_data = ingest_resp.json()
        news_summary = real_data.get("news_data", "No news found")
        technicals = json.dumps(real_data.get("market_data", {}))
        
        # 2. Synthesize with Gemini
        result = generate_synthesis(ticker, news_summary, technicals)
        result["ticker"] = ticker
        
        # 3. Attach Raw Data for Display
        result["price"] = real_data.get("market_data", {}).get("current_price")
        result["options"] = real_data.get("market_data", {}).get("options_summary")
        return result
    except Exception as e:
        print(f"Error analyzing {ticker}: {e}")
        return None

@app.get("/dashboard")
def get_dashboard():
    """
    Scans the market movers and returns a ranked list.
    """
    # 1. Get Candidate List
    try:
        movers_resp = requests.get(f"{INGESTION_URL}/market-movers", timeout=10)
        candidates = movers_resp.json().get("tickers", [])
    except:
        # Fallback if ingestion is busy
        candidates = ["NVDA", "TSLA", "AAPL", "AMD", "MSFT"]

    # 2. Parallel Processing (Scan 5 at a time)
    results = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        future_to_ticker = {executor.submit(_analyze_single_ticker_helper, t): t for t in candidates}
        for future in as_completed(future_to_ticker):
            data = future.result()
            if data and data.get("signal") != "ERROR":
                results.append(data)

    # 3. Ranking Logic (Buy > Sell > Neutral)
    def sort_key(x):
        sig = x.get("signal", "NEUTRAL")
        conf = x.get("confidence", 0)
        if sig == "BUY": return 300 + conf
        if sig == "SELL": return 200 + conf
        return 100 + conf

    results.sort(key=sort_key, reverse=True)

    return {"top_stocks": results}

@app.post("/analyze")
def analyze_stock(request: AnalyzeRequest):
    # Reuse helper for single stock
    res = _analyze_single_ticker_helper(request.ticker)
    if not res:
        return {"signal": "ERROR", "reasoning": "Analysis failed"}
    return res

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
