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
def health_check():
    return {"status": "Brain is pulsing", "ingestion_url": INGESTION_URL}

def _analyze_single_ticker_helper(ticker: str):
    try:
        # 1. Fetch Data
        ingest_resp = requests.get(f"{INGESTION_URL}/fetch/{ticker}", timeout=60)
        if ingest_resp.status_code != 200: return None
        
        real_data = ingest_resp.json()
        market_data = real_data.get("market_data", {})
        news_summary = real_data.get("news_data", "")
        insider_data = real_data.get("insider_data", {})
        
        # 2. Run Forecast
        forecast = run_forecast(market_data.get("history", {}))
        
        # 3. Run Synthesis
        technicals_payload = {
            "current_price": market_data.get("current_price"),
            "options_sentiment": market_data.get("options_summary"),
            "prophet_forecast": forecast,
            "insider_activity": insider_data,
            "earnings_alert": market_data.get("earnings_alert")
        }
        
        ai_result = generate_synthesis(ticker, news_summary, json.dumps(technicals_payload))
        
        # 4. Merge for Frontend
        ai_result["ticker"] = ticker
        ai_result["price"] = market_data.get("current_price")
        ai_result["prophet"] = forecast
        ai_result["insider"] = insider_data
        ai_result["options"] = market_data.get("options_summary")
        
        # Pass through Metadata for Heatmap & Catalysts
        ai_result["sector"] = market_data.get("sector", "Unknown")
        ai_result["market_cap"] = market_data.get("market_cap", 0)
        ai_result["earnings_alert"] = market_data.get("earnings_alert", "None")
        
        return ai_result
        
    except Exception as e:
        print(f"Error {ticker}: {e}")
        return None

@app.get("/dashboard")
def get_dashboard():
    try:
        movers = requests.get(f"{INGESTION_URL}/market-movers", timeout=10).json().get("tickers", [])
    except:
        movers = ["NVDA", "AAPL", "TSLA"]

    results = []
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_to_ticker = {executor.submit(_analyze_single_ticker_helper, t): t for t in movers}
        for future in as_completed(future_to_ticker):
            data = future.result()
            if data and data.get("signal") != "ERROR":
                results.append(data)

    if results:
        final_payload = {
            "timestamp": time.time(),
            "count": len(results),
            "top_stocks": results
        }
        save_scan_result(final_payload)

    return {"top_stocks": results}

@app.post("/analyze")
def analyze_stock(request: AnalyzeRequest):
    return _analyze_single_ticker_helper(request.ticker)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
