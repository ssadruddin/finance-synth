from prophet import Prophet
import pandas as pd
import logging
import numpy as np

# Silence Prophet logs
logging.getLogger('cmdstanpy').setLevel(logging.WARNING)
logging.getLogger('prophet').setLevel(logging.WARNING)

def run_forecast(history_data: dict, days=30):
    """
    Robust Prophet forecasting. Handles messy JSON dictionary inputs from Ingestion.
    """
    try:
        if not history_data:
            return None

        # 1. Reconstruct DataFrame
        df = pd.DataFrame(history_data)
        
        # 2. Find Date Column (Robust Search)
        date_col = None
        # Common yfinance index/column names
        candidates = ['Date', 'date', 'index', 'timestamp', 'Datetime']
        
        for col in df.columns:
            if col in candidates:
                date_col = col
                break
        
        # If still not found, check if the index is the date but got reset to numbers?
        # No, ingestion usually sends it as a column now.
        # If no date column, we generate a generic date range (last resort)
        if not date_col:
            # Create dummy dates (not ideal but prevents NULL)
            df['ds'] = pd.date_range(end=pd.Timestamp.now(), periods=len(df))
        else:
            df['ds'] = pd.to_datetime(df[date_col])

        # 3. Find Price Column
        price_col = None
        for col in df.columns:
            if col.lower() == 'close':
                price_col = col
                break
        
        if not price_col: return {"error": "No Close price"}
        
        df['y'] = df[price_col]
        
        # 4. Train Model
        model = Prophet(daily_seasonality=True, yearly_seasonality=False)
        model.fit(df)
        
        # 5. Forecast
        future = model.make_future_dataframe(periods=days)
        forecast = model.predict(future)
        
        # 6. Metrics
        current = df['y'].iloc[-1]
        future_val = forecast['yhat'].iloc[-1]
        
        # Safety: Handle Numpy types
        trend_pct = float(((future_val - current) / current) * 100)
        
        return {
            "current_price": round(float(current), 2),
            "predicted_price_30d": round(float(future_val), 2),
            "trend_pct": round(trend_pct, 2),
            "signal": "BULLISH" if trend_pct > 2 else "BEARISH" if trend_pct < -2 else "FLAT"
        }
        
    except Exception as e:
        print(f"Prophet Failed: {e}")
        return None
