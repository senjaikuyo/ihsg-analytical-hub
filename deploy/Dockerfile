FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY deploy/requirements-server.txt .
RUN pip install --no-cache-dir -r requirements-server.txt
COPY . .
CMD ["python", "-u", "jalankan.py", "0.0.0.0"]
