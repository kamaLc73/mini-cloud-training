FROM python:3.10-slim

WORKDIR /mlflow

# Installation de MLflow
RUN pip install --no-cache-dir mlflow==2.16.2 psycopg2-binary

# Création des répertoires
RUN mkdir -p /mlflow/artifacts

# Exposition du port
EXPOSE 5000

# La commande est définie dans docker-compose.yml