FROM python:3.9-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código de la aplicación
COPY src/ ./src/
COPY scripts/ ./scripts/
COPY config/ ./config/

# Crear directorios necesarios
RUN mkdir -p logs state

# Variables de entorno por defecto
ENV NASA_API_KEY=DEMO_KEY
ENV COLLECTION_INTERVAL_HOURS=24
ENV LOG_LEVEL=INFO
ENV PYTHONPATH=/app

# Salud check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Comando por defecto
CMD ["python", "scripts/run_archivist.py"]