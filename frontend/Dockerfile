# frontend/Dockerfile

# 1. Use a lightweight Python base
FROM python:3.11-slim

# 2. Set working directory
WORKDIR /app

# 3. Copy requirements (we will create this file next)
COPY requirements.txt .

# 4. Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the app code
COPY . .

# 6. Expose the port Cloud Run expects
EXPOSE 8080

# 7. CRITICAL: Run Streamlit on 0.0.0.0:8080
# We use the $PORT environment variable if available, otherwise default to 8080
# We need to disable CORS and XSRF because Firebase sits in front of the container
# ... (rest of your dockerfile)

# Force Streamlit to run on port 8080 and disable all blockers
CMD ["streamlit", "run", "app.py", \
    "--server.port=8080", \
    "--server.address=0.0.0.0", \
    "--server.enableCORS=false", \
    "--server.enableXsrfProtection=false", \
    "--server.enableWebsocketCompression=false", \
    "--browser.gatherUsageStats=false"]
    
