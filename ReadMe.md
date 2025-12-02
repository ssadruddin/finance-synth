# **🚀 Finance Synth: AI Market Intelligence Platform**

**Finance Synth** is an institutional-grade market analysis dashboard that democratizes hedge-fund level insights. It replaces static stock screeners with a dynamic, agentic AI pipeline that synthesizes quantitative data (Price, Volatility, Options Flow) with qualitative data (News Sentiment, Insider Trading) to generate actionable "Buy/Sell" signals.

## **🎯 Purpose & Intention**

The goal of Finance Synth is to solve the "Analysis Paralysis" problem retail investors face. Instead of presenting raw numbers, the system acts as a **Synthetic Analyst Team**:

1. **The Data Engineer:** Scrapes and cleans messy market data.  
2. **The Quant:** Runs statistical forecasting models (Prophet).  
3. **The Detective:** Checks for insider trading and anomalies.  
4. **The Analyst:** Uses LLMs (Gemini) to write a coherent thesis.

## **🛠️ Tech Stack**

### **Core Infrastructure (Google Cloud)**

* **Compute:** Google Cloud Run (Serverless Containers).  
* **Storage:** Google Cloud Storage (GCS) for the "Time Machine" (Persistence).  
* **Security:** Workload Identity Federation (GitHub Actions \<-\> GCP).  
* **IaC:** Terraform.  
* **CI/CD:** GitHub Actions.

### **The "Brain" (Backend Service)**

* **Language:** Python 3.11.  
* **Framework:** FastAPI (Async).  
* **AI Model:** **Gemini 2.5 Flash-Lite** (Optimized for speed and reasoning).  
* **MLOps:** **Facebook Prophet** (Time-series forecasting).  
* **Concurrency:** ThreadPoolExecutor for parallel market scanning.

### **The "Spy" (Ingestion Service)**

* **Role:** Stealth Data Collection.  
* **Browser Emulation:** curl\_cffi (Impersonates Chrome 110 to bypass Yahoo Finance 429 blocks).  
* **Data Sources:** yfinance, feedparser (Google News RSS), lxml (Wikipedia/StockAnalysis scraping).

### **The "Face" (Frontend Service)**

* **Framework:** Streamlit.  
* **Visualization:** Plotly (Treemaps), Native Metrics.

## **🔄 Data Flow Architecture**

1. **Trigger:** User clicks "Scan Market" on the Frontend.  
2. **Orchestration:** Backend receives request and spins up 2 parallel worker threads.  
3. **Discovery:** Ingestion Service dynamically scrapes stockanalysis.com to get a fresh list of S\&P 500 movers.  
4. **Extraction (The Spy):**  
   * Fetches OHLCV Price Data (6 months history).  
   * Calculates Implied Volatility.  
   * **Options Scanner:** Calculates Put/Call Ratios to detect bearish/bullish sentiment.  
   * **Insider Sniffer:** Scrapes SEC Form 4 data to detect CEO/Director buying/selling.  
   * **News Reader:** Parses Google Finance RSS feeds for recent headlines.  
5. **Forecasting (The Quant):** Backend feeds price history into **Facebook Prophet** to project a 30-day trend.  
6. **Synthesis (The Analyst):**  
   * All data (Prophet forecast, Options data, Insider info, News) is bundled into a prompt.  
   * **Gemini 2.5 Flash-Lite** analyzes the bundle and outputs a JSON signal (BUY/SELL/NEUTRAL \+ Reasoning).  
7. **Persistence (Time Machine):** The full result set is saved as a JSON blob to GCS (gs://bucket/scans/YYYY-MM-DD/).  
8. **Visualization:** Frontend renders the "Triage" dashboard and Sentiment Heatmap.

## **📅 Feature Release Roadmap**

| Version | Release Status | Feature Description |
| :---- | :---- | :---- |
| **v0.1** | ✅ **Released** | Infrastructure Setup (Terraform), Basic Frontend/Backend connection. |
| **v0.2** | ✅ **Released** | Microservices Split. Added dedicated Ingestion Container. |
| **v1.0** | ✅ **Released** | **Stealth Mode:** Added curl\_cffi to bypass API blocking. |
| **v1.1** | ✅ **Released** | **Options Scanner:** Put/Call Ratio analysis added. |
| **v1.2** | ✅ **Released** | **MLOps Integration:** Facebook Prophet added for quantitative forecasting. |
| **v1.3** | ✅ **Released** | **The Sniffer:** Insider Trading analysis added. |
| **v1.4** | ✅ **Released** | **Time Machine:** Automated persistence to Google Cloud Storage. |
| **v1.5** | ✅ **Released** | **Visual Dashboard:** 3-Column Triage Layout \+ Sector Heatmaps (Plotly). |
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

## **⚠️ Disclaimer**

*This tool is for informational and educational purposes only. It aggregates public data and applies AI synthesis. It is not financial advice. The "Buy/Sell" signals are AI hallucinations based on provided data and should not be the sole basis for investment decisions.*