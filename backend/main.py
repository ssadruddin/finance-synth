from fastapi import FastAPI
from pydantic import BaseModel
from services.synthesis import generate_synthesis
from services.forecasting import run_forecast
from services.storage import save_scan_result
import os
import requests
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

app = FastAPI(title="Finance Synth Brain")
INGESTION_URL = os.getenv("INGESTION_URL", "https://finance-ingestion-1014670225936.us-east1.run.app")

class AnalyzeRequest(BaseModel):
    ticker: str

@app.get("/")
def health_check(): return {"status": "Brain Online"}

def _analyze_helper(ticker: str, macro=None, mode="lite"):
    try:
        resp = requests.get(f"{INGESTION_URL}/fetch/{ticker}", timeout=60)
        if resp.status_code != 200: return None
        
        data = resp.json()
        mkt = data.get("market_data", {})
        
        forecast = run_forecast(mkt.get("history", {}))
        
        payload = {
            "price": mkt.get("current_price"),
            "options": mkt.get("options_summary"),
            "events": mkt.get("events"),
            "prophet": forecast,
            "insider": data.get("insider_data"),
            "politics": data.get("political_data"),
            "social": data.get("social_data"),
            "macro": macro
        }
        
        result = generate_synthesis(ticker, data.get("news_data", ""), json.dumps(payload), mode=mode)
        
        # Merge for UI
        result.update({
            "ticker": ticker,
            "price": mkt.get("current_price"),
            "prophet": forecast,
            "insider": data.get("insider_data"),
            "politics": data.get("political_data"),
            "social": data.get("social_data"),
            "options": mkt.get("options_summary"),
            "events": mkt.get("events"),
            "sector": mkt.get("sector"),
            "market_cap": mkt.get("market_cap")
        })
        
        return result
    except Exception as e:
        print(f"Error {ticker}: {e}")
        return None

@app.get("/dashboard")
def get_dashboard():
    try: macro = requests.get(f"{INGESTION_URL}/macro", timeout=20).json()
    except: macro = {}
    
    try: tickers = requests.get(f"{INGESTION_URL}/market-movers", timeout=10).json().get("tickers", [])
    except: tickers = ["NVDA", "TSLA", "AAPL"]

    results = []
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = {executor.submit(_analyze_helper, t, macro, "lite"): t for t in tickers}
        for f in as_completed(futures):
            res = f.result()
            if res and res.get("signal") != "ERROR": results.append(res)

    if results: save_scan_result({"timestamp": time.time(), "macro": macro, "data": results})
    return {"top_stocks": results, "macro": macro}

@app.post("/analyze")
def analyze_stock(request: AnalyzeRequest):
    try: macro = requests.get(f"{INGESTION_URL}/macro", timeout=5).json()
    except: macro = {}
    return _analyze_helper(request.ticker, macro, mode="pro")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))