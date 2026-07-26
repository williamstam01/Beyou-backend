FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# A maioria dos serviços de hospedagem (Render, Railway, Fly.io) injeta
# a porta certa na variável de ambiente $PORT -- por isso não fixamos 8000 aqui.
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
