import duckdb
import os

# We get the bucket name from Environment Variables (we will set this later)
BUCKET_NAME = os.getenv("GCS_BUCKET_NAME", "finance-synth-data-lake")

def get_db_connection():
    """
    Creates an in-memory DuckDB connection that can read from GCS.
    """
    con = duckdb.connect(database=':memory:')
    
    # Install/Load the httpfs extension to talk to Google Cloud Storage
    con.execute("INSTALL httpfs; LOAD httpfs;")
    
    # Authenticate automatically using the Cloud Run Service Account
    # (No manual keys needed thanks to our Terraform setup!)
    con.execute("SET s3_region='us-east1';")
    con.execute("SET s3_endpoint='storage.googleapis.com';")
    
    return con

def save_signal(ticker: str, signal_data: dict):
    """
    Saves a processed signal to GCS as a Parquet file.
    """
    import polars as pl
    
    # Convert dict to Polars DataFrame
    df = pl.DataFrame([signal_data])
    
    # Generate a unique filename (e.g., AAPL_2025-10-25.parquet)
    filename = f"gs://{BUCKET_NAME}/signals/{ticker}_{signal_data['date']}.parquet"
    
    # Write to GCS (using Polars directly for speed)
    # Note: We need a temporary local write or direct GCS write via gcsfs. 
    # For MVP, let's keep it simple: Return the DF for now.
    return df
  
