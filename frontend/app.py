import streamlit as st
import requests
import os
import pandas as pd
import plotly.express as px

# --- CONFIGURATION ---
BACKEND_URL = os.getenv("BACKEND_URL", "https://finance-backend-1014670225936.us-east1.run.app")

st.set_page_config(layout="wide", page_title="Finance Synth")
st.title("🚀 Market Intelligence Dashboard")

# --- TABS ---
tab_dash, tab_viz, tab_single = st.tabs(["📊 Market Scanner", "🗺️ Heatmap & Catalysts", "🔍 Deep Dive"])

def get_signal_color(signal):
    if signal == "BUY": return "green"
    if signal == "SELL": return "red"
    return "gray"

# --- TAB 1: SCANNER ---
with tab_dash:
    if st.button("Scan Market (S&P 500 Sample)", type="primary"):
        with st.spinner("Scanning market... (This takes ~60s)"):
            try:
                response = requests.get(f"{BACKEND_URL}/dashboard", timeout=300)
                
                if response.status_code == 200:
                    data = response.json().get("top_stocks", [])
                    if not data:
                        st.warning("No opportunities found.")
                    else:
                        # Save to session state for other tabs
                        st.session_state['scan_data'] = data
                        
                        # Sort into buckets
                        buys = [x for x in data if x.get('signal') == "BUY"]
                        sells = [x for x in data if x.get('signal') == "SELL"]
                        neutrals = [x for x in data if x.get('signal') == "NEUTRAL"]
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.header(f"✅ Top Buys ({len(buys)})")
                            for item in buys:
                                with st.container(border=True):
                                    st.subheader(f"{item['ticker']} ${item.get('price', 'N/A')}")
                                    st.progress(item.get('confidence', 0) / 100)
                                    st.info(item.get('reasoning', ''))
                                    
                        with col2:
                            st.header(f"❌ Top Sells ({len(sells)})")
                            for item in sells:
                                with st.container(border=True):
                                    st.subheader(f"{item['ticker']} ${item.get('price', 'N/A')}")
                                    st.progress(item.get('confidence', 0) / 100)
                                    st.error(item.get('reasoning', ''))

                        with col3:
                            st.header(f"⏸️ Neutral ({len(neutrals)})")
                            for item in neutrals:
                                 with st.container(border=True):
                                    st.markdown(f"**{item['ticker']}**: {item.get('reasoning')}")

                else:
                    st.error(f"Scan failed: {response.text}")
            except Exception as e:
                st.error(f"Scan failed: {e}")

# --- TAB 2: VISUALIZATION (Heatmap & Catalysts) ---
with tab_viz:
    if 'scan_data' in st.session_state:
        data = st.session_state['scan_data']
        df = pd.DataFrame(data)
        
        # 1. Sentiment Heatmap (Treemap)
        st.subheader("🌡️ Market Sentiment Heatmap")
        if not df.empty:
            # Map signals to numeric for color scale
            df['color_val'] = df['signal'].map({"BUY": 1, "NEUTRAL": 0, "SELL": -1})
            
            fig = px.treemap(
                df, 
                path=[px.Constant("Market"), 'sector', 'ticker'], 
                values='market_cap',
                color='color_val',
                color_continuous_scale='RdYlGn',
                color_continuous_midpoint=0,
                hover_data=['price', 'confidence', 'reasoning'],
                title="Market Sentiment by Sector (Size = Market Cap)"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # 2. Catalyst Hunter
        st.subheader("🚨 Catalyst Hunter (Earnings & Events)")
        catalysts = [x for x in data if x.get('earnings_alert') == "Upcoming"]
        
        if catalysts:
            for item in catalysts:
                st.warning(f"📅 **{item['ticker']}**: Earnings Approaching! Volatility expected.")
        else:
            st.info("No immediate earnings catalysts detected in this batch.")
            
    else:
        st.info("Please run a scan in the 'Market Scanner' tab first.")

# --- TAB 3: DEEP DIVE ---
with tab_single:
    ticker = st.text_input("Ticker", value="NVDA").upper()
    if st.button("Analyze"):
        with st.spinner("Analyzing..."):
            try:
                data = requests.post(f"{BACKEND_URL}/analyze", json={"ticker": ticker}).json()
                st.json(data)
            except Exception as e:
                st.error(f"Error: {e}")
