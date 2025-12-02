import google.generativeai as genai
import os
import json
import re

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def extract_json(text):
    """
    Robustly finds JSON in a string, even if Gemini adds markdown or chatter.
    """
    try:
        # 1. Try direct parse
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 2. Regex to find the first { ... } block
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except:
            pass
    
    return None

def generate_synthesis(ticker: str, news_text: str, technicals: str):
    """
    Sends data to Gemini 2.5 Flash-Lite to get a Buy/Sell synthesis.
    """
    # Using the latest lightweight model for speed & reliability
    model = genai.GenerativeModel('gemini-2.5-flash-lite')
    
    prompt = f"""
    Role: Hedge Fund Analyst.
    Task: Analyze {ticker} based ONLY on the data provided below.
    
    Data Sources:
    1. Technicals (Price, Options Sentiment, Prophet Forecast, Insider Trading): {technicals}
    2. News Headlines: {news_text}
    
    Instructions:
    - Synthesize the "Hard Data" (Prophet Trend, Options Ratio, Insider Buys) with the "Soft Data" (News Sentiment).
    - If Prophet predicts UP and Insiders are Buying -> Strong BUY.
    - If Prophet predicts DOWN and News is bad -> Strong SELL.
    
    Output Format: JSON ONLY. No markdown. No conversational text.
    Structure:
    {{
        "signal": "BUY" | "SELL" | "NEUTRAL",
        "confidence": <int 0-100>,
        "reasoning": "<string max 25 words>"
    }}
    """
    
    try:
        # Check if Key is present
        if not os.getenv("GEMINI_API_KEY"):
            print("CRITICAL: GEMINI_API_KEY is missing in environment variables.")
            return {"signal": "ERROR", "reasoning": "Server Config Error: API Key missing"}

        response = model.generate_content(prompt)
        
        # Check for blocked responses (Safety filters)
        if not response.parts:
            print(f"Gemini Blocked Response: {response.prompt_feedback}")
            return {"signal": "NEUTRAL", "reasoning": "AI Safety Filter triggered."}

        raw_text = response.text
        data = extract_json(raw_text)
        
        if not data:
            print(f"JSON Parse Failed. Raw Output: {raw_text}")
            return {"signal": "ERROR", "reasoning": "AI Output format invalid"}
            
        return data

    except Exception as e:
        print(f"Gemini API Error: {str(e)}")
        # Return the actual error to the UI for debugging
        return {"signal": "ERROR", "reasoning": f"AI Error: {str(e)}"}
