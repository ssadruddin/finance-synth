import streamlit as st
import pandas as pd

st.set_page_config(page_title="Finance Synth", layout="wide")

st.title("💸 Financial Data Synthesizer")
st.markdown("### Powered by Google Cloud Run & GitHub Actions")

# Dummy Data for MVP check
data = {
    "Ticker": ["AAPL", "GOOGL", "TSLA", "NVDA"],
    "Sentiment": ["Bullish", "Neutral", "Bearish", "Strong Bull"],
    "Score": [0.8, 0.5, -0.6, 0.95]
}
df = pd.DataFrame(data)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Market Pulse")
    st.dataframe(df)

with col2:
    st.subheader("Sentiment Visualization")
    st.bar_chart(df.set_index("Ticker")["Score"])