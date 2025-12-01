import streamlit as st
import requests
import os
import pandas as pd

# --- CONFIGURATION ---
# We hardcode the URL you provided (or use env var if set)
BACKEND_URL = os.getenv("BACKEND_URL", "https://finance-backend-1014670225936.us-east1.run.app")

st.set_page_config(layout="wide", page_title="Finance Synth")
st.title("🚀 Market Intelligence Dashboard")

# --- TABS ---
tab_dashboard, tab_single = st.tabs(["🔥 Top Opportunities", "🔍 Deep Dive"])

# --- TAB 1: DASHBOARD ---
with tab_dashboard:
    st.write("Scans Top 20 Market Movers & Options Activity")
    
    if st.button("Scan Market", type="primary"):
        with st.spinner("Scanning market movers... (This takes ~30 seconds)"):
            try:
                response = requests.get(f"{BACKEND_URL}/dashboard", timeout=120)
                if response.status_code == 200:
                    data = response.json().get("top_stocks", [])
                    
                    if not data:
                        st.warning("No data returned. Check backend logs.")
                    
                    # Layout: 3 Columns
                    cols = st.columns(3)
                    for i, item in enumerate(data):
                        with cols[i % 3]:
                            # Color Coding
                            signal = item.get('signal', 'NEUTRAL')
                            color = "green" if signal == "BUY" else "red" if signal == "SELL" else "gray"
                            
                            with st.container(border=True):
                                st.markdown(f"### {item['ticker']} ${item.get('price', 'N/A')}")
                                st.markdown(f"<h2 style='color:{color}'>{signal}</h2>", unsafe_allow_html=True)
                                st.progress(item.get('confidence', 0) / 100)
                                st.caption(item.get('reasoning', ''))
                                
                                # Options Data
                                opt = item.get("options", {})
                                if opt and "put_call_ratio" in opt:
                                    st.divider()
                                    st.write("**Options Signal**")
                                    st.write(f"P/C Ratio: `{opt['put_call_ratio']}`")
                                    st.write(f"Sentiment: **{opt['sentiment']}**")

                else:
                    st.error(f"Dashboard scan failed: {response.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")

# --- TAB 2: SINGLE STOCK ---
with tab_single:
    ticker = st.text_input("Enter Ticker", value="NVDA").upper()
    if st.button("Analyze Ticker"):
        with st.spinner(f"Analyzing {ticker}..."):
            try:
                response = requests.post(f"{BACKEND_URL}/analyze", json={"ticker": ticker}, timeout=60)
                if response.status_code == 200:
                    data = response.json()
                    
                    signal = data.get("signal", "NEUTRAL")
                    color = "green" if signal == "BUY" else "red" if signal == "SELL" else "gray"
                    
                    st.markdown(f"# {signal} ({data.get('confidence')}%)")
                    st.write(data.get("reasoning"))
                    
                    # Show Options Data if available in single view
                    if "options" in data:
                         st.info(f"Options Data: {data['options']}")

                    with st.expander("Show Raw Data"):
                        st.json(data)
                else:
                    st.error("Error analyzing ticker")
            except Exception as e:
                st.error(f"Error: {e}")
