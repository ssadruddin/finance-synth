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
    """
    Orchestrates the full analysis pipeline:
    1. Fetch Data (Ingestion)
    2. Quantitative Forecast (Prophet)
    3. Qualitative Synthesis (Gemini)
    """
    try:
        # 1. Fetch Data (Price + Options + News + Insider)
        # Increased timeout for heavy data load
        ingest_resp = requests.get(f"{INGESTION_URL}/fetch/{ticker}", timeout=60)
        
        if ingest_resp.status_code != 200: 
            print(f"Ingestion failed for {ticker}")
            return None
        
        real_data = ingest_resp.json()
        market_data = real_data.get("market_data", {})
        news_summary = real_data.get("news_data", "")
        insider_data = real_data.get("insider_data", {})
        
        # 2. Run Prophet Forecast (Quantitative)
        # We pass the historical data dictionary
        forecast = run_forecast(market_data.get("history", {}))
        
        # 3. Run Gemini Synthesis (Qualitative)
        # We pass a rich context object to Gemini so it sees the math
        technicals_payload = {
            "current_price": market_data.get("current_price"),
            "options_sentiment": market_data.get("options_summary"),
            "prophet_forecast": forecast,
            "insider_activity": insider_data
        }
        
        ai_result = generate_synthesis(ticker, news_summary, json.dumps(technicals_payload))
        
        # 4. Merge Results for Frontend Display
        ai_result["ticker"] = ticker
        ai_result["price"] = market_data.get("current_price")
        ai_result["prophet"] = forecast
        ai_result["insider"] = insider_data
        ai_result["options"] = market_data.get("options_summary")
        
        return ai_result
        
    except Exception as e:
        print(f"Pipeline Error {ticker}: {e}")
        return None

@app.get("/dashboard")
def get_dashboard():
    """
    Scans the market, runs analysis, saves to Time Machine, and returns results.
    """
    # 1. Get List
    try:
        movers_resp = requests.get(f"{INGESTION_URL}/market-movers", timeout=10)
        candidates = movers_resp.json().get("tickers", [])
    except:
        candidates = ["NVDA", "AAPL", "TSLA", "AMD", "MSFT"]

    # 2. Parallel Processing
    # We limit to 2 workers to prevent OOM kills (Prophet is memory heavy) 
    # and Rate Limits (Gemini)
    results = []
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_to_ticker = {executor.submit(_analyze_single_ticker_helper, t): t for t in candidates}
        for future in as_completed(future_to_ticker):
            data = future.result()
            if data and data.get("signal") != "ERROR":
                results.append(data)

    # 3. Time Machine: Save the result for backtesting
    if results:
        final_payload = {
            "timestamp": time.time(),
            "count": len(results),
            "top_stocks": results
        }
        # Fire and forget (don't block response)
        save_scan_result(final_payload)

    return {"top_stocks": results}

@app.post("/analyze")
def analyze_stock(request: AnalyzeRequest):
    res = _analyze_single_ticker_helper(request.ticker)
    if not res:
        return {"signal": "ERROR", "reasoning": "Analysis pipeline failed"}
    return res

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
