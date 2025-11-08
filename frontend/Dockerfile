FROM python:3.10-slim

WORKDIR /app

# Installation des dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code
COPY . .

# Exposition du port Streamlit
EXPOSE 8501

# Configuration Streamlit
RUN mkdir -p ~/.streamlit && \
    echo "[server]\nport = 8501\naddress = 0.0.0.0\nheadless = true\nenableCORS = false\nenableXsrfProtection = false\n" > ~/.streamlit/config.toml

# Commande de démarrage
CMD ["streamlit", "run", "app.py"]