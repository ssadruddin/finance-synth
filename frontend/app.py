import streamlit as st
import os

st.set_page_config(layout="wide", page_title="Finance Synth")

st.title("Finance Synthesis Engine 🚀")
st.write("Current Status: System Online")

# Debugging info (Safe to show in MVP)
port = os.environ.get("PORT", "Not Set")
st.info(f"Container running on port: {port}")
