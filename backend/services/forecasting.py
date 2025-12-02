from prophet import Prophet
import pandas as pd
import logging

# Mute Prophet logs (it can be noisy)
logging.getLogger('cmdstanpy').setLevel(logging.WARNING)
logging.getLogger('prophet').setLevel(logging.WARNING)

def run_forecast(history_data: dict, days=30):
    """
    Uses Facebook Prophet to predict the trend for the next 30 days.
    Input: history_data from yfinance (dictionary format)
    Output: Dictionary with signal, trend percentage, and predicted price.
    """
    try:
        if not history_data:
            return None

        # 1. Convert dictionary back to DataFrame
        # yfinance history comes as {col: {index: value}} or list format from our ingestion service
        df = pd.DataFrame(history_data)
        
        # Prophet requires columns: 'ds' (Date) and 'y' (Value)
        # Check if 'Date' is a column or index
        if 'Date' in df.columns:
            df['ds'] = pd.to_datetime(df['Date'])
        elif 'index' in df.columns:
            df['ds'] = pd.to_datetime(df['index'])
        else:
            # Assume index is the date if no column found
            df = df.reset_index()
            df['ds'] = pd.to_datetime(df.iloc[:, 0])

        # Map the 'Close' price to 'y'
        # Handle cases where column names might be lowercase
        col_map = {c.lower(): c for c in df.columns}
        if 'close' in col_map:
            df['y'] = df[col_map['close']]
        else:
            return {"error": "No Close price column found"}
        
        # 2. Train Prophet Model
        # Daily seasonality is key for stocks
        model = Prophet(daily_seasonality=True, yearly_seasonality=False)
        model.fit(df)
        
        # 3. Make Future Dataframe
        future = model.make_future_dataframe(periods=days)
        forecast = model.predict(future)
        
        # 4. Extract Key Metrics
        current_price = df['y'].iloc[-1]
        future_price = forecast['yhat'].iloc[-1]
        trend_pct = ((future_price - current_price) / current_price) * 100
        
        signal = "NEUTRAL"
        if trend_pct > 2.0:
            signal = "BULLISH"
        elif trend_pct < -2.0:
            signal = "BEARISH"
        
        return {
            "current_price": round(float(current_price), 2),
            "predicted_price_30d": round(float(future_price), 2),
            "trend_pct": round(float(trend_pct), 2),
            "signal": signal
        }
        
    except Exception as e:
        print(f"Prophet Forecast Error: {e}")
        return None
