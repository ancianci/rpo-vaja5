FROM python:3.12-slim

# Prepreči ustvarjanje .pyc datotek in omogoči takojšen izpis logov
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Najprej namestimo odvisnosti zaradi boljšega predpomnjenja (Docker layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kopiramo izvorno kodo aplikacije
COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
