#!/bin/bash

# Script de despliegue en producción
set -e

echo "🚀 Iniciando despliegue en producción..."

# Variables de entorno
export COMPOSE_PROJECT_NAME=exoplanet-system
export COMPOSE_FILE=docker-compose.production.yml

# Verificar que las variables de entorno requeridas estén definidas
required_vars=("NASA_API_KEY" "OPENAI_API_KEY" "POSTGRES_PASSWORD" "REDIS_PASSWORD")

for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        echo "❌ Variable de entorno requerida no definida: $var"
        exit 1
    fi
done

# Construir y desplegar servicios
echo "📦 Construyendo y desplegando servicios..."
docker-compose up -d --build

# Esperar a que los servicios estén saludables
echo "⏳ Esperando a que los servicios estén listos..."
sleep 30

# Verificar el estado de los servicios
echo "🔍 Verificando estado de los servicios..."
docker-compose ps

# Ejecutar migraciones de base de datos
echo "🔄 Ejecutando migraciones de base de datos..."
docker-compose exec api-server python scripts/run_migrations.py

# Verificar que la API esté respondiendo
echo "🔍 Verificando salud de la API..."
curl -f http://localhost:8080/health || {
    echo "❌ La API no está respondiendo correctamente"
    exit 1
}

echo "🎉 Despliegue completado exitosamente!"
echo "📊 Panel de control: http://localhost:8080/dashboard"
echo "📚 Documentación API: http://localhost:8080/docs"