from google.cloud import storage
import os
import json
from datetime import datetime

# Get bucket name from env var injected by Cloud Run
BUCKET_NAME = os.getenv("GCS_BUCKET_NAME")

def save_scan_result(data: dict):
    """
    Saves the dashboard scan result to GCS as a JSON file.
    This creates a historical record for backtesting.
    Path: gs://BUCKET/scans/YYYY-MM-DD/HH-MM-SS_dashboard.json
    """
    if not BUCKET_NAME:
        print("Time Machine Warning: No GCS_BUCKET_NAME set. Skipping save.")
        return

    try:
        # Create a hierarchical path: Year-Month-Day / File
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H-%M-%S")
        filename = f"scans/{date_str}/{time_str}_dashboard.json"
        
        # Initialize GCS Client (Auths automatically via Cloud Run Service Account)
        client = storage.Client()
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(filename)
        
        # Upload data as JSON
        blob.upload_from_string(
            json.dumps(data, indent=2),
            content_type='application/json'
        )
        print(f"Time Machine: Successfully saved scan to gs://{BUCKET_NAME}/{filename}")
        
    except Exception as e:
        print(f"Time Machine Error: Failed to save to GCS: {e}")
