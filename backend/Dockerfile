FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for Prophet (C++ compiler)
# libgomp1 is required for parallel processing in Prophet
RUN apt-get update && \
    apt-get install -y git build-essential libgomp1 && \
    rm -rf /var/lib/apt/lists/*

RUN pip install --upgrade pip

COPY requirements.txt .
# Install with timeout to handle large Prophet build
RUN pip install --no-cache-dir --default-timeout=100 -r requirements.txt

COPY . .

EXPOSE 8080

CMD ["python", "main.py"]
