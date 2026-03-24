FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . ./investor_hunter/

CMD adk web --port $PORT --host 0.0.0.0 /app/investor_hunter
