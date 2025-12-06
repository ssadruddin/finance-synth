# **🚀 Finance Synth: AI Market Intelligence Platform**

**Finance Synth** is an institutional-grade market analysis dashboard that democratizes hedge-fund level insights. It replaces static stock screeners with a dynamic, agentic AI pipeline that synthesizes quantitative data (Price, Volatility, Options Flow) with qualitative data (News Sentiment, Insider Trading, Politics) to generate actionable "Buy/Sell" signals.

## **🎯 Purpose & Intention**

The goal of Finance Synth is to solve the "Analysis Paralysis" problem retail investors face. Instead of presenting raw numbers, the system acts as a **Synthetic Analyst Team**:

1. **The Data Engineer:** Scrapes and cleans messy market data from diverse sources (Yahoo, Google, Wikipedia).  
2. **The Quant:** Runs statistical forecasting models (Prophet) and analyzes options volatility.  
3. **The Detective:** Checks for insider trading, congressional activity, and retail hype anomalies.  
4. **The Macro Strategist:** Monitors global yields (10Y Treasury), VIX, and sector rotation.  
5. **The Analyst:** Uses LLMs (Gemini) to write a coherent thesis and recommend specific option strategies.

## **🛠️ Tech Stack**

### **Core Infrastructure (Google Cloud)**

* **Compute:** Google Cloud Run (Serverless Containers for Frontend, Backend, Ingestion).  
* **Storage:** Google Cloud Storage (GCS) for the "Time Machine" (Persistence).  
* **Security:** Workload Identity Federation (GitHub Actions \<-\> GCP) and Firebase Authentication.  
* **IaC:** Terraform.  
* **CI/CD:** GitHub Actions.

### **The "Brain" (Backend Service)**

* **Language:** Python 3.11.  
* **Framework:** FastAPI (Async).  
* **AI Model:** **Dual-Brain Architecture**  
  * **Scanner:** Gemini 2.5 Flash-Lite (Speed/Cost optimized).  
  * **Deep Dive:** Gemini 2.5 Pro (Reasoning/Depth optimized).  
* **MLOps:** **Facebook Prophet** (Time-series forecasting with C++ compilation).  
* **Concurrency:** ThreadPoolExecutor for parallel market scanning.

### **The "Spy" (Ingestion Service)**

* **Role:** Stealth Data Collection & Aggregation.  
* **Browser Emulation:** curl\_cffi (Impersonates Chrome 110 to bypass Yahoo Finance 429 blocks).  
* **Data Sources:**  
  * yfinance (Price, Options, Insider Data).  
  * feedparser (Google News RSS targeted at Bloomberg/CNBC).  
  * lxml / pandas (Scraping S\&P 500 lists from StockAnalysis/Wikipedia).

### **The "Face" (Frontend Service)**

* **Framework:** Streamlit.  
* **Visualization:** Plotly (Sector Heatmaps), Native Metrics.  
* **Authentication:** Firebase Admin SDK (Verifies JWT tokens from Vylos Launchpad).

## **🔄 Data Flow Architecture**

1. **Trigger:** User logs in via Vylos Launchpad \-\> Redirects to Finance App with Token.  
2. **Gatekeeper:** Frontend validates Firebase Token. If valid, loads Dashboard.  
3. **Orchestration:** User clicks "Scan Market". Backend spins up 2 parallel worker threads.  
4. **Discovery:** Ingestion Service dynamically scrapes stockanalysis.com to get the current S\&P 500 list, prioritizes VIP tickers (NVDA, TSLA), and selects a random batch of 25\.  
5. **Extraction (The Spy):**  
   * **Market:** Fetches OHLCV (6mo history) & Volatility.  
   * **Options:** Calculates Put/Call Ratios & ATM Strikes.  
   * **Insider Sniffer:** Scrapes SEC Form 4 data for CEO/Director trades.  
   * **Congressional Tracker:** Simulates/Scrapes Senate trading activity.  
   * **Social Degenerate Scanner:** Detects "Mooning" stocks via Volume/Price velocity.  
   * **Macro God:** Fetches 10Y Yields, VIX, and Sector Rotation ETFs.  
6. **Forecasting (The Quant):** Backend feeds price history into **Facebook Prophet** to project a 30-day trend.  
7. **Synthesis (The Analyst):**  
   * All data is bundled into a "Chain of Thought" prompt.  
   * **Gemini** analyzes the bundle, debates the Bull/Bear case, and outputs a JSON signal.  
8. **Persistence (Time Machine):** The full result set is saved as a JSON blob to GCS (gs://bucket/scans/YYYY-MM-DD/).  
9. **Visualization:** Frontend renders the "Triage" dashboard, Heatmaps, and Strategy Cards.

## **📅 Feature Release Roadmap**

| Version | Release Status | Feature Description |
| :---- | :---- | :---- |
| **v0.1** | ✅ **Released** | Infrastructure Setup (Terraform), Basic Frontend/Backend connection. |
| **v0.2** | ✅ **Released** | Microservices Split (Frontend, Backend, Ingestion). |
| **v1.0** | ✅ **Released** | **Stealth Mode:** Added curl\_cffi to bypass Yahoo API blocking. |
| **v1.1** | ✅ **Released** | **Options Scanner:** Put/Call Ratio analysis added. |
| **v1.2** | ✅ **Released** | **MLOps Integration:** Facebook Prophet added for quantitative forecasting. |
| **v1.3** | ✅ **Released** | **The Sniffer:** Insider Trading & Congressional analysis added. |
| **v1.4** | ✅ **Released** | **Time Machine:** Automated persistence to Google Cloud Storage. |
| **v1.5** | ✅ **Released** | **Visual Dashboard:** 3-Column Triage Layout \+ Sector Heatmaps (Plotly). |
| **v1.6** | ✅ **Released** | **Macro God:** Added Treasury Yields, VIX, and Sector Rotation analysis. |
| **v1.7** | ✅ **Released** | **Gatekeeper:** Integrated Firebase Authentication (Cross-Project Verification). |
| **v1.8** | ✅ **Released** | **Dual Brain:** Split AI logic into Lite (Scanner) and Pro (Deep Dive) models. |
| **v2.0** | 🚧 *Planned* | Portfolio Health Check (Risk Officer) & SMS Alerts. |

## **📦 Open Source Libraries Used**

* **fastapi / uvicorn**: High-performance API framework.  
* **streamlit**: Rapid UI development.  
* **yfinance**: Market data retrieval.  
* **prophet**: Time-series forecasting (by Meta).  
* **curl\_cffi**: TLS fingerprint impersonation (critical for scraping).  
* **feedparser**: Robust RSS parsing.  
* **google-generativeai**: Gemini SDK.  
* **plotly**: Interactive financial charting.  
* **firebase-admin**: Authentication & Security.  
* **lxml / html5lib**: HTML Parsing for dynamic lists.

## **⚠️ Disclaimer**

*This tool is for informational and educational purposes only. It aggregates public data and applies AI synthesis. It is not financial advice. The "Buy/Sell" signals are AI hallucinations based on provided data and should not be the sole basis for investment decisions.*
