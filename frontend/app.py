import streamlit as st
import requests
import os
import pandas as pd
import json

# --- CONFIGURATION ---
# We hardcode the URL you provided (or use env var if set)
BACKEND_URL = os.getenv("BACKEND_URL", "https://finance-backend-1014670225936.us-east1.run.app")

st.set_page_config(layout="wide", page_title="Finance Synth")

# --- UI HEADER ---
st.title("🤖 AI Finance Synthesis Engine")
st.markdown(f"**Status:** Connected to Brain at `{BACKEND_URL}`")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("Analysis Parameters")
    ticker = st.text_input("Enter Ticker Symbol", value="NVDA").upper()
    
    st.markdown("---")
    st.caption("Data Sources:")
    st.checkbox("Market Data (Yahoo)", value=True, disabled=True)
    st.checkbox("News Sentiment (Google)", value=True, disabled=True)
    
    analyze_btn = st.button("Generate Synthesis", type="primary")

# --- MAIN LOGIC ---
if analyze_btn:
    if not ticker:
        st.error("Please enter a ticker.")
    else:
        # Create tabs for organization
        tab1, tab2, tab3 = st.tabs(["🛡️ Synthesis", "📊 Market Data", "📰 Raw News"])
        
        with tab1:
            with st.spinner(f"📡 Intercepting data for {ticker}..."):
                try:
                    # 1. CALL THE BACKEND
                    payload = {"ticker": ticker}
                    response = requests.post(f"{BACKEND_URL}/analyze", json=payload, timeout=60)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Display the AI Signal
                        signal = data.get("signal", "NEUTRAL")
                        confidence = data.get("confidence", 0)
                        color = "green" if signal == "BUY" else "red" if signal == "SELL" else "gray"
                        
                        st.markdown(f"""
                        <div style="padding: 20px; border-radius: 10px; border: 2px solid {color}; text-align: center;">
                            <h1 style="color: {color}; margin:0;">{signal}</h1>
                            <h3 style="margin:0;">Confidence: {confidence}%</h3>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.subheader("Reasoning")
                        st.write(data.get("reasoning", "No reasoning provided."))
                        
                    else:
                        st.error(f"Backend Error: {response.text}")
                        
                except Exception as e:
                    st.error(f"Connection Failed: {e}")

        # Placeholder tabs for now (populated in next phase)
        with tab2:
            st.info("Raw market data visualization coming in MVP Phase 2")
        with tab3:
            st.info("Raw news feed coming in MVP Phase 2")
