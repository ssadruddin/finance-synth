import google.generativeai as genai
import os
import json
import re

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def extract_json(text):
    try:
        return json.loads(text)
    except:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try: return json.loads(match.group(0))
            except: pass
    return None

def generate_synthesis(ticker: str, news_text: str, technicals: str):
    model = genai.GenerativeModel('gemini-2.5-flash-lite')
    
    prompt = f"""
    Role: Senior Derivatives Trader.
    Task: Analyze {ticker}.
    
    Input Data:
    - Technicals & Options Chain: {technicals}
    - News: {news_text}
    
    Your Goal:
    1. Determine BUY/SELL signal based on Prophet Trend + Insider Activity.
    2. Recommend a specific OPTIONS STRATEGY based on the provided ATM strikes.
       - If Bullish -> Recommend Long Call (Strike = ATM Call Strike).
       - If Bearish -> Recommend Long Put (Strike = ATM Put Strike).
       - If Neutral -> Recommend Iron Condor or Cash.
       
    Output JSON ONLY:
    {{
        "signal": "BUY" | "SELL" | "NEUTRAL",
        "confidence": <int 0-100>,
        "reasoning": "<string max 25 words>",
        "strategy": "e.g. Buy $140 Call (Exp: 2025-01-20)"
    }}
    """
    
    try:
        if not os.getenv("GEMINI_API_KEY"):
            return {"signal": "ERROR", "reasoning": "Missing API Key"}

        response = model.generate_content(prompt)
        data = extract_json(response.text)
        
        if not data:
            return {"signal": "ERROR", "reasoning": "AI Parse Failed"}
            
        return data

    except Exception as e:
        return {"signal": "ERROR", "reasoning": str(e)}
