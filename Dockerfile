FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY app/ .

RUN mkdir -p /data

EXPOSE 5000

# Variable d'environnement par défaut
ENV ENVIRONMENT=dev

# Lancer l'application
CMD ["python", "app.py"]
