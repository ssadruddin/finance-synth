from fastapi import FastAPI
from pydantic import BaseModel
from services.synthesis import generate_synthesis
import os
import requests
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Optional

app = FastAPI(title="Finance Synth Brain")

# URL for the Ingestion Service (matches the Cloud Run pattern)
INGESTION_URL = os.getenv("INGESTION_URL", "https://finance-ingestion-1014670225936.us-east1.run.app")

class AnalyzeRequest(BaseModel):
    ticker: str

@app.get("/")
def health_check():
    # Debug info to ensure keys are loaded
    key_status = "Loaded" if os.getenv("GEMINI_API_KEY") else "MISSING"
    return {"status": "Brain is pulsing", "key_status": key_status, "ingestion_url": INGESTION_URL}

def _analyze_single_ticker_helper(ticker: str):
    """
    Helper function to fetch data and run synthesis for a single ticker.
    """
    try:
        # 1. Fetch Data from Ingestion Service
        # We set a timeout to prevent hanging threads
        ingest_resp = requests.get(f"{INGESTION_URL}/fetch/{ticker}", timeout=45)
        
        if ingest_resp.status_code != 200:
            print(f"Ingestion failed for {ticker}: {ingest_resp.status_code}")
            return None
        
        real_data = ingest_resp.json()
        
        # Safe extraction of data
        news_summary = real_data.get("news_data", "No news found")
        technicals = json.dumps(real_data.get("market_data", {}))
        
        # 2. Synthesize with Gemini
        result = generate_synthesis(ticker, news_summary, technicals)
        result["ticker"] = ticker
        
        # 3. Add Raw Data for Display in Frontend
        result["price"] = real_data.get("market_data", {}).get("current_price")
        result["options"] = real_data.get("market_data", {}).get("options_summary")
        return result

    except Exception as e:
        print(f"Pipeline Error {ticker}: {e}")
        return None

@app.get("/dashboard")
def get_dashboard():
    """
    Scans market movers in parallel and returns a ranked list.
    """
    # 1. Get Candidate List from Ingestion
    try:
        movers_resp = requests.get(f"{INGESTION_URL}/market-movers", timeout=10)
        candidates = movers_resp.json().get("tickers", [])
    except Exception as e:
        print(f"Failed to fetch market movers: {e}")
        # Fallback list if ingestion list endpoint fails
        candidates = ["NVDA", "TSLA", "AAPL", "AMD", "MSFT"]

    # 2. Parallel Analysis
    # We limit max_workers to 2 to prevent hitting Gemini API rate limits
    results = []
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_to_ticker = {executor.submit(_analyze_single_ticker_helper, t): t for t in candidates}
        
        for future in as_completed(future_to_ticker):
            data = future.result()
            # Only add successful analyses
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
    """
    Single stock analysis endpoint.
    """
    res = _analyze_single_ticker_helper(request.ticker)
    
    if not res:
        return {"signal": "ERROR", "reasoning": "Analysis failed completely. Check backend logs."}
        
    return res

if __name__ == "__main__":
    import uvicorn
    # Cloud Run injects PORT, default to 8080 for local testing
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
