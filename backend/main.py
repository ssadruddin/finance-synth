from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from services.synthesis import generate_synthesis
import os

app = FastAPI(title="Finance Synth Brain")

class AnalyzeRequest(BaseModel):
    ticker: str
    news_summary: str
    technicals: str

@app.get("/")
def health_check():
    return {"status": "Brain is pulsing", "bucket": os.getenv("GCS_BUCKET_NAME")}

@app.post("/analyze")
def analyze_stock(request: AnalyzeRequest):
    """
    The main endpoint. Frontend sends data -> We ask Gemini -> We return the Signal.
    """
    result = generate_synthesis(
        request.ticker, 
        request.news_summary, 
        request.technicals
    )
    return result

if __name__ == "__main__":
    import uvicorn
    # Listen on port 8080 for Cloud Run
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
  
