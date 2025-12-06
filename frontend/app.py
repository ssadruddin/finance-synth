import streamlit as st
import requests
import os
import pandas as pd
import plotly.express as px
from auth import get_token_from_url, validate_token

# --- 1. CONFIG MUST BE FIRST ---
# This must be the very first Streamlit command to avoid errors
st.set_page_config(layout="wide", page_title="Finance Synth")

# --- 2. AUTHENTICATION GATE ---
# Check for token in URL query params
token = get_token_from_url()

# Validate the token with Firebase
# If token is missing or invalid, user will be None
user = validate_token(token)

if not user:
    # --- ACCESS DENIED SCREEN ---
    st.error("🔒 Access Denied")
    st.warning("You must log in via the Vylos Launchpad to access this terminal.")
    
    col1, col2 = st.columns(2)
    with col1:
        # Button to manually redirect if auto-redirect fails
        st.link_button("Go to Launchpad", "https://vylos.ca")
    
    # Auto-redirect using meta tag (JavaScript redirect)
    st.markdown('<meta http-equiv="refresh" content="2;url=https://vylos.ca">', unsafe_allow_html=True)
    
    # CRITICAL: Stop execution here so no app data renders for unauthenticated users
    st.stop()

# --- 3. APP LOADS ONLY IF AUTH PASSES ---
# If we reach here, the user is authenticated.
BACKEND_URL = os.getenv("BACKEND_URL", "https://finance-backend-1014670225936.us-east1.run.app")

st.title("🚀 Market Intelligence Platform")
st.caption(f"Authenticated as: {user.get('email', 'User')}")

# TABS
tab_dash, tab_macro, tab_whales, tab_deep = st.tabs(["📊 Scanner", "🌍 Macro", "🐋 Whales & Degens", "🔎 Deep Dive"])

# --- SHARED STATE ---
if 'scan_data' not in st.session_state:
    st.session_state['scan_data'] = []
if 'macro_data' not in st.session_state:
    st.session_state['macro_data'] = {}

# --- TAB 1: SCANNER ---
with tab_dash:
    if st.button("Scan Market", type="primary"):
        with st.spinner("Scanning..."):
            try:
                resp = requests.get(f"{BACKEND_URL}/dashboard", timeout=300).json()
                st.session_state['scan_data'] = resp.get("top_stocks", [])
                st.session_state['macro_data'] = resp.get("macro", {})
            except Exception as e:
                st.error(f"Scan Failed: {e}")

    data = st.session_state['scan_data']
    if data:
        buys = [x for x in data if x['signal'] == "BUY"]
        sells = [x for x in data if x['signal'] == "SELL"]
        
        c1, c2 = st.columns(2)
        with c1:
            st.header(f"✅ Buys ({len(buys)})")
            for i in buys:
                with st.container(border=True):
                    st.subheader(f"{i['ticker']} ${i.get('price')}")
                    st.progress(i.get('confidence', 0)/100)
                    st.write(f"**Strategy:** {i.get('strategy')}")
                    st.info(i.get('reasoning'))
        with c2:
            st.header(f"❌ Sells ({len(sells)})")
            for i in sells:
                with st.container(border=True):
                    st.subheader(f"{i['ticker']} ${i.get('price')}")
                    st.progress(i.get('confidence', 0)/100)
                    st.error(i.get('reasoning'))

# --- TAB 2: MACRO ---
with tab_macro:
    macro = st.session_state['macro_data']
    if macro:
        climate = macro.get('climate', {})
        c1, c2, c3 = st.columns(3)
        c1.metric("10Y Yield", climate.get('10y_yield'), climate.get('yield_trend'))
        c2.metric("VIX", climate.get('vix'), climate.get('market_regime'))
        
        sectors = macro.get('sectors', [])
        if sectors:
            df = pd.DataFrame(sectors)
            fig = px.bar(df, x='sector', y='perf_1mo', color='perf_1mo', color_continuous_scale='RdYlGn', title="Sector Rotation")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Run Scan to load Macro data.")

# --- TAB 3: WHALES & DEGENS ---
with tab_whales:
    st.header("🚨 Unusual Activity Monitor")
    data = st.session_state['scan_data']
    if data:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("🏛️ Congressional & Insider Trades")
            for i in data:
                pol = i.get('politics', {})
                ins = i.get('insider', {})
                if pol.get('status') != "No recent filings" or ins.get('sentiment') != "NEUTRAL":
                    with st.container(border=True):
                        st.write(f"**{i['ticker']}**")
                        if pol.get('status') != "No recent filings":
                            st.warning(f"Congress: {pol.get('politician')} ({pol.get('action')} {pol.get('amount')})")
                        if ins.get('sentiment') != "NEUTRAL":
                            st.info(f"Insider: {ins.get('sentiment')} ({ins.get('net_shares')} shares)")
        with c2:
            st.subheader("🚀 Retail Hype (High Volatility)")
            for i in data:
                soc = i.get('social', {})
                if soc.get('hype_score', 0) > 50:
                    with st.container(border=True):
                        st.write(f"**{i['ticker']}**")
                        st.error(f"Sentiment: {soc.get('sentiment')}")
                        st.metric("Vol Ratio", soc.get('vol_ratio'))
    else:
        st.info("Run Scan first.")

# --- TAB 4: DEEP DIVE ---
with tab_deep:
    ticker = st.text_input("Ticker", value="NVDA").upper()
    if st.button("Deep Analysis"):
        with st.spinner("Analyzing..."):
            data = requests.post(f"{BACKEND_URL}/analyze", json={"ticker": ticker}, timeout=120).json()
            
            c1, c2 = st.columns(2)
            c1.metric("Signal", data.get('signal'), f"{data.get('confidence')}%")
            c2.metric("Price", f"${data.get('price')}")
            
            st.success(f"**Strategy:** {data.get('strategy')}")
            st.write(data.get('reasoning'))
            
            # Events
            events = data.get('events', {})
            if events:
                st.subheader("📅 Corporate Calendar")
                e1, e2 = st.columns(2)
                with e1:
                    st.write("**Recent Splits**")
                    for s in events.get('splits', []): st.write(f"- {s}")
                with e2:
                    st.write("**Earnings**")
                    df_earn = pd.DataFrame(events.get('earnings', []))
                    if not df_earn.empty: st.dataframe(df_earn, hide_index=True)