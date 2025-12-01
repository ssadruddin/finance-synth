from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from services.synthesis import generate_synthesis
import os
import requests
import json

app = FastAPI(title="Finance Synth Brain")

# PREDICTED URL for Ingestion Service
INGESTION_URL = os.getenv("INGESTION_URL", "https://finance-ingestion-1014670225936.us-east1.run.app")

class AnalyzeRequest(BaseModel):
    ticker: str
    # We no longer require news/technicals from frontend
    # The backend fetches them!

@app.get("/")
def health_check():
    return {"status": "Brain is pulsing", "ingestion_url": INGESTION_URL}

@app.post("/analyze")
def analyze_stock(request: AnalyzeRequest):
    """
    1. Call Ingestion Service to get Data
    2. Call Gemini to Synthesize
    """
    print(f"Analyzing {request.ticker}...")
    
    # --- STEP 1: FETCH DATA ---
    try:
        ingest_resp = requests.get(f"{INGESTION_URL}/fetch/{request.ticker}", timeout=30)
        if ingest_resp.status_code != 200:
            return {"signal": "ERROR", "reasoning": "Failed to fetch market data from Ingestion service."}
        
        real_data = ingest_resp.json()
        
        # Format for Gemini
        news_summary = real_data.get("news_data", "No news found")
        technicals = json.dumps(real_data.get("market_data", {}))
        
    except Exception as e:
        return {"signal": "ERROR", "reasoning": f"Ingestion Connection Failed: {str(e)}"}

    # --- STEP 2: SYNTHESIZE (Gemini) ---
    result = generate_synthesis(
        request.ticker, 
        news_summary, 
        technicals
    )
    
    # Merge the real data back into the response so Frontend can see it if needed
    result["raw_data"] = real_data
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
