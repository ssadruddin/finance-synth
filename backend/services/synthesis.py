import google.generativeai as genai
import os
import json

# Configure Gemini
# We will inject this API Key via Google Cloud Secrets later
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def generate_synthesis(ticker: str, news_text: str, technicals: str):
    """
    Sends data to Gemini 1.5 Flash to get a Buy/Sell synthesis.
    """
    model = genai.GenerativeModel('gemini-1.5-flash')
    
    prompt = f"""
    Act as a Hedge Fund Manager. 
    Analyze the following data for Ticker: {ticker}
    
    1. Technical Indicators: {technicals}
    2. Recent News Summaries: {news_text}
    
    Output a JSON object ONLY:
    {{
        "signal": "BUY" or "SELL" or "NEUTRAL",
        "confidence": (0-100),
        "reasoning": "Keep it punchy. Max 2 sentences."
    }}
    """
    
    try:
        response = model.generate_content(prompt)
        # Clean up code blocks if the model adds them
        clean_text = response.text.replace("```json", "").replace("```", "")
        return json.loads(clean_text)
    except Exception as e:
        return {"error": str(e), "signal": "ERROR"}
      
