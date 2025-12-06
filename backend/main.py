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
        # 1. Fetch Data
        resp = requests.get(f"{INGESTION_URL}/fetch/{ticker}", timeout=60)
        if resp.status_code != 200: return None
        
        data = resp.json()
        mkt = data.get("market_data", {})
        
        # 2. Forecast
        forecast = run_forecast(mkt.get("history", {}))
        
        # 3. Synthesize
        payload = {
            "price": mkt.get("current_price"),
            "options": mkt.get("options_summary"),
            "prophet": forecast,
            "insider": data.get("insider_data"),
            "politics": data.get("political_data"),
            "social": data.get("social_data"),
            "macro": macro
        }
        
        result = generate_synthesis(ticker, data.get("news_data", ""), json.dumps(payload), mode=mode)
        
        # 4. Merge for UI
        result["ticker"] = ticker
        result["price"] = mkt.get("current_price")
        result["prophet"] = forecast
        result["insider"] = data.get("insider_data")
        result["politics"] = data.get("political_data")
        result["social"] = data.get("social_data")
        result["options"] = mkt.get("options_summary")
        result["sector"] = mkt.get("sector")
        result["market_cap"] = mkt.get("market_cap")
        result["earnings_alert"] = mkt.get("earnings_alert")
        
        return result
    except Exception as e:
        print(f"Error {ticker}: {e}")
        return None

@app.get("/dashboard")
def get_dashboard():
    # 1. Fetch Global Macro
    try: macro = requests.get(f"{INGESTION_URL}/macro", timeout=20).json()
    except: macro = {}
    
    # 2. Fetch List
    try: tickers = requests.get(f"{INGESTION_URL}/market-movers", timeout=10).json().get("tickers", [])
    except: tickers = ["NVDA", "TSLA", "AAPL", "AMD", "MSFT"]

    # 3. Parallel Scan (Lite Model)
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
    # 4. Deep Dive (Pro Model + Macro)
    try: macro = requests.get(f"{INGESTION_URL}/macro", timeout=5).json()
    except: macro = {}
    return _analyze_helper(request.ticker, macro, mode="pro")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))