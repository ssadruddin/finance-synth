import streamlit as st
import requests
import os
import pandas as pd
import plotly.express as px

BACKEND_URL = os.getenv("BACKEND_URL", "https://finance-backend-1014670225936.us-east1.run.app")

st.set_page_config(layout="wide", page_title="Finance Synth")
st.title("🚀 Market Intelligence Dashboard")

tab_dash, tab_viz, tab_single = st.tabs(["📊 Market Scanner", "🗺️ Heatmap", "🔍 Deep Dive"])

# --- SCANNER ---
with tab_dash:
    if st.button("Scan Market (S&P 500 Sample)", type="primary"):
        with st.spinner("Running AI + Prophet Analysis..."):
            try:
                response = requests.get(f"{BACKEND_URL}/dashboard", timeout=300)
                data = response.json().get("top_stocks", [])
                st.session_state['scan_data'] = data
                
                if not data:
                    st.warning("No opportunities found.")
                else:
                    buys = [x for x in data if x.get('signal') == "BUY"]
                    sells = [x for x in data if x.get('signal') == "SELL"]
                    neutrals = [x for x in data if x.get('signal') == "NEUTRAL"]
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.header(f"✅ Top Buys ({len(buys)})")
                        for item in buys:
                            with st.container(border=True):
                                st.subheader(f"{item['ticker']} ${item.get('price', 'N/A')}")
                                st.write(f"**Strategy:** {item.get('strategy', 'N/A')}")
                                st.progress(item.get('confidence', 0) / 100)
                                st.caption(item.get('reasoning'))

                    with col2:
                        st.header(f"❌ Top Sells ({len(sells)})")
                        for item in sells:
                             with st.container(border=True):
                                st.subheader(f"{item['ticker']} ${item.get('price', 'N/A')}")
                                st.write(f"**Strategy:** {item.get('strategy', 'N/A')}")
                                st.progress(item.get('confidence', 0) / 100)
                                st.error(item.get('reasoning'))

                    with col3:
                        st.header(f"⏸️ Neutral")
                        for item in neutrals:
                             st.markdown(f"**{item['ticker']}**: {item.get('reasoning')}")

            except Exception as e:
                st.error(f"Scan failed: {e}")

# --- VISUALIZATION ---
with tab_viz:
    if 'scan_data' in st.session_state:
        df = pd.DataFrame(st.session_state['scan_data'])
        if not df.empty:
            df['color_val'] = df['signal'].map({"BUY": 1, "NEUTRAL": 0, "SELL": -1})
            fig = px.treemap(
                df, path=[px.Constant("Market"), 'sector', 'ticker'], values='market_cap',
                color='color_val', color_continuous_scale='RdYlGn', color_continuous_midpoint=0
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Run a scan first.")

# --- DEEP DIVE (Polished) ---
with tab_single:
    ticker = st.text_input("Ticker", value="NVDA").upper()
    if st.button("Analyze"):
        with st.spinner("Analyzing..."):
            try:
                data = requests.post(f"{BACKEND_URL}/analyze", json={"ticker": ticker}, timeout=120).json()
                
                # Top Level Metrics
                c1, c2, c3 = st.columns(3)
                c1.metric("Signal", data.get('signal'), f"{data.get('confidence')}% Conf")
                c2.metric("Price", f"${data.get('price')}")
                
                if data.get('prophet'):
                    p = data['prophet']
                    c3.metric("Prophet Forecast (30d)", f"${p.get('predicted_price_30d')}", f"{p.get('trend_pct')}%")

                # Strategy Box
                st.success(f"💡 **Recommended Strategy:** {data.get('strategy', 'No strategy generated')}")
                st.info(f"**Reasoning:** {data.get('reasoning')}")

                # Detailed Data Table
                st.subheader("Financial Data")
                
                # flatten data for table
                table_data = {
                    "Metric": ["Insider Sentiment", "Net Insider Shares", "Options P/C Ratio", "Options Sentiment"],
                    "Value": [
                        data.get('insider', {}).get('sentiment', 'N/A'),
                        data.get('insider', {}).get('net_shares', 'N/A'),
                        data.get('options', {}).get('put_call_ratio', 'N/A'),
                        data.get('options', {}).get('sentiment', 'N/A')
                    ]
                }
                st.dataframe(pd.DataFrame(table_data), hide_index=True, use_container_width=True)

            except Exception as e:
                st.error(f"Error: {e}")
