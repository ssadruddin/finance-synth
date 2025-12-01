FROM python:3.11-slim

WORKDIR /app

# Install git as some python packages might need it
RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Cloud Run expects port 8080
EXPOSE 8080

CMD ["python", "main.py"]
