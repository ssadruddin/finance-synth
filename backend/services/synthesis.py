import google.generativeai as genai
import os
import json
import re

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def extract_json(text):
    try: return json.loads(text)
    except:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try: return json.loads(match.group(0))
            except: pass
    return None

def generate_synthesis(ticker: str, news_text: str, technicals: str, mode="lite"):
    """
    mode='lite' -> Gemini 2.5 Flash-Lite (Scanner)
    mode='pro'  -> Gemini 2.5 Pro (Deep Dive)
    """
    model_name = 'gemini-2.5-flash-lite' if mode == 'lite' else 'gemini-2.5-pro'
    model = genai.GenerativeModel(model_name)
    
    prompt = f"""
    Role: Institutional Portfolio Manager.
    Task: {'Quick Scan' if mode == 'lite' else 'Deep Dive Investment Memo'} for {ticker}.
    
    Data Packet:
    {technicals}
    News Wire:
    {news_text}
    
    Instructions:
    1. Synthesize Prophet Trend, Options Ratio, Insider Trades, Politics, and Macro Regime.
    2. Determine signal (BUY/SELL/NEUTRAL).
    3. {'Be concise.' if mode == 'lite' else 'Think step-by-step. Debate the Bull/Bear case. Provide detailed reasoning.'}
    4. Recommend an Options Strategy (e.g., 'Long Call' or 'Iron Condor') based on the ATM strikes provided in the data.
    
    Output JSON ONLY:
    {{
        "signal": "BUY" | "SELL" | "NEUTRAL",
        "confidence": <int 0-100>,
        "reasoning": "<{'Max 2 sentences' if mode == 'lite' else 'Detailed paragraph'}>",
        "strategy": "<Specific Options Play using ATM strikes>"
    }}
    """
    
    try:
        if not os.getenv("GEMINI_API_KEY"): return {"signal": "ERROR", "reasoning": "Missing API Key"}
        response = model.generate_content(prompt)
        data = extract_json(response.text)
        return data if data else {"signal": "ERROR", "reasoning": "Parse Failed"}
    except Exception as e:
        return {"signal": "ERROR", "reasoning": str(e)}