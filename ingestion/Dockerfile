FROM python:3.11-slim

WORKDIR /app

# Install git and system dependencies
# Clean up apt cache to keep image small
RUN apt-get update && \
    apt-get install -y git curl && \
    rm -rf /var/lib/apt/lists/*

# Upgrade pip to ensure smooth installation of wheels
RUN pip install --upgrade pip

# Force Rebuild Trigger (Change date if needed to force new build)
# DATE: 2025-12-01

COPY requirements.txt .
# Install dependencies with no cache to ensure we get the latest versions
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Cloud Run expects port 8080
EXPOSE 8080

CMD ["python", "main.py"]
