import streamlit as st
import requests
import os

# --- CONFIGURATION ---
# Connects to the Backend Service
BACKEND_URL = os.getenv("BACKEND_URL", "https://finance-backend-1014670225936.us-east1.run.app")

st.set_page_config(layout="wide", page_title="Finance Synth")
st.title("🚀 Market Intelligence Dashboard")

# --- TABS ---
tab_dash, tab_single = st.tabs(["📊 Market Scanner", "🔍 Deep Dive"])

# --- TAB 1: DASHBOARD (The 3-Column Scanner) ---
with tab_dash:
    st.write("Scans Top 50 Market Movers using AI + Prophet + Options Analysis")
    
    if st.button("Scan Market (S&P 50)", type="primary"):
        with st.spinner("Running AI + Prophet Analysis... (This takes ~60s)"):
            try:
                response = requests.get(f"{BACKEND_URL}/dashboard", timeout=300)
                
                if response.status_code == 200:
                    data = response.json().get("top_stocks", [])
                    
                    if not data:
                        st.warning("No opportunities found. Check backend logs.")
                    
                    # Sort items into buckets based on the AI Signal
                    buys = [x for x in data if x.get('signal') == "BUY"]
                    sells = [x for x in data if x.get('signal') == "SELL"]
                    neutrals = [x for x in data if x.get('signal') == "NEUTRAL"]
                    
                    # Layout: 3 Columns for Triage
                    col1, col2, col3 = st.columns(3)
                    
                    # COLUMN 1: BUY SIGNALS
                    with col1:
                        st.header(f"✅ Top Buys ({len(buys)})")
                        for item in buys:
                            with st.container(border=True):
                                st.subheader(f"{item['ticker']} ${item.get('price', 'N/A')}")
                                st.write(f"**Confidence:** {item.get('confidence', 0)}%")
                                
                                # Display Prophet Signal
                                if item.get('prophet'):
                                    p = item['prophet']
                                    st.caption(f"📈 Prophet Trend: {p.get('signal')} ({p.get('trend_pct')}% in 30d)")
                                
                                # Display Insider Signal
                                if item.get('insider'):
                                    ins = item['insider']
                                    st.caption(f"🕴️ Insider: {ins.get('sentiment')} ({ins.get('net_shares')} net shares)")
                                    
                                st.info(item.get('reasoning', 'No reasoning'))
                                
                    # COLUMN 2: SELL SIGNALS
                    with col2:
                        st.header(f"❌ Top Sells ({len(sells)})")
                        for item in sells:
                            with st.container(border=True):
                                st.subheader(f"{item['ticker']} ${item.get('price', 'N/A')}")
                                st.write(f"**Confidence:** {item.get('confidence', 0)}%")
                                if item.get('prophet'):
                                    p = item['prophet']
                                    st.caption(f"📉 Prophet Trend: {p.get('signal')} ({p.get('trend_pct')}% in 30d)")
                                st.error(item.get('reasoning', 'No reasoning'))

                    # COLUMN 3: NEUTRAL SIGNALS
                    with col3:
                        st.header(f"⏸️ Neutral ({len(neutrals)})")
                        for item in neutrals:
                             with st.container(border=True):
                                st.markdown(f"**{item['ticker']}**: {item.get('reasoning')}")
                else:
                    st.error(f"Dashboard scan failed: {response.text}")
                        
            except Exception as e:
                st.error(f"Scan failed: {e}")

# --- TAB 2: SINGLE STOCK (Detailed View) ---
with tab_single:
    ticker = st.text_input("Enter Ticker", value="NVDA").upper()
    if st.button("Analyze Ticker"):
        with st.spinner(f"Analyzing {ticker}..."):
            try:
                response = requests.post(f"{BACKEND_URL}/analyze", json={"ticker": ticker}, timeout=120)
                if response.status_code == 200:
                    data = response.json()
                    
                    signal = data.get("signal", "NEUTRAL")
                    color = "green" if signal == "BUY" else "red" if signal == "SELL" else "gray"
                    
                    # Header
                    st.markdown(f"# {signal} ({data.get('confidence')}% Confidence)")
                    st.markdown(f"### Reasoning")
                    st.write(data.get("reasoning"))
                    
                    # Prophet Visualization
                    if data.get("prophet"):
                        p = data['prophet']
                        st.metric("Predicted 30d Price", f"${p.get('predicted_price_30d')}", f"{p.get('trend_pct')}% Trend")

                    # Insider Visualization
                    if data.get("insider"):
                        i = data['insider']
                        st.info(f"Insider Activity: {i.get('sentiment')} - {i.get('details')}")

                    # Options Visualization
                    if data.get("options"):
                        o = data['options']
                        # Handle case where options might be None or missing keys
                        if isinstance(o, dict) and "put_call_ratio" in o:
                            st.warning(f"Options Sentiment: {o.get('sentiment')} (P/C Ratio: {o.get('put_call_ratio')})")

                    with st.expander("Show Raw JSON Data"):
                        st.json(data)
                else:
                    st.error(f"Error analyzing ticker: {response.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")
