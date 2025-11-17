# Usa Python 3.13 slim come base
FROM python:3.13-slim

# Imposta la directory di lavoro
WORKDIR /app

# Installa le dipendenze di sistema necessarie
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copia il file requirements e installa le dipendenze Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia tutto il codice dell'applicazione
COPY . .

# Esponi la porta (Fly.io userà la variabile PORT)
EXPOSE 8080

# Usa gunicorn per la produzione
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "app:app"]

