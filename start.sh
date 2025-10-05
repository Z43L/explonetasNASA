#!/bin/bash

# Script de inicio para Exoplanet Archivist con Docker
# Este script configura y ejecuta toda la aplicación usando Docker Compose

set -e

echo "🚀 Iniciando Exoplanet Archivist con Docker..."

# Verificar si Docker está instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado. Por favor instala Docker primero."
    exit 1
fi

# Verificar si Docker Compose está disponible
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose no está disponible. Por favor instala Docker Compose."
    exit 1
fi

# Crear archivo .env si no existe
if [ ! -f .env ]; then
    echo "📝 Creando archivo .env desde .env.example..."
    cp .env.example .env
    echo "⚠️  IMPORTANTE: Edita el archivo .env con tus claves API reales antes de continuar."
    echo "   - NASA_API_KEY: Obtén una en https://api.nasa.gov/"
    echo "   - OPENROUTER_API_KEY: Obtén una en https://openrouter.ai/"
    echo ""
    read -p "¿Has configurado tus claves API en .env? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Por favor configura tus claves API en .env y vuelve a ejecutar este script."
        exit 1
    fi
fi

# Crear directorios necesarios
echo "📁 Creando directorios necesarios..."
mkdir -p logs data

# Construir y iniciar servicios
echo "🐳 Construyendo e iniciando servicios con Docker Compose..."
if command -v docker-compose &> /dev/null; then
    docker-compose up --build -d
else
    docker compose up --build -d
fi

# Esperar a que los servicios estén listos
echo "⏳ Esperando a que los servicios estén listos..."
echo "   - Vector Database (ChromaDB): http://localhost:8000"
echo "   - API Backend: http://localhost:8080"
echo "   - Frontend: http://localhost:3000"
echo "   - Redis: localhost:6379"
echo "   - PostgreSQL: localhost:5432"

# Función para verificar si un servicio está listo
check_service() {
    local url=$1
    local service_name=$2
    local max_attempts=30
    local attempt=1

    while [ $attempt -le $max_attempts ]; do
        if curl -f -s "$url" > /dev/null 2>&1; then
            echo "✅ $service_name está listo"
            return 0
        fi
        echo "⏳ Esperando a $service_name... (intento $attempt/$max_attempts)"
        sleep 2
        ((attempt++))
    done

    echo "❌ $service_name no respondió después de $max_attempts intentos"
    return 1
}

# Verificar servicios
check_service "http://localhost:8000/api/v1/heartbeat" "Vector Database"
check_service "http://localhost:8080/health" "API Backend"

echo ""
echo "🎉 ¡Todos los servicios están ejecutándose!"
echo ""
echo "🌐 Accede a la aplicación en: http://localhost:3000"
echo ""
echo "📊 Servicios disponibles:"
echo "   • Frontend (React):     http://localhost:3000"
echo "   • API Backend (FastAPI): http://localhost:8080"
echo "   • Documentación API:    http://localhost:8080/docs"
echo "   • Vector DB (ChromaDB): http://localhost:8000"
echo ""
echo "🛑 Para detener: docker-compose down (o docker compose down)"
echo "📝 Para ver logs: docker-compose logs -f [servicio]"
echo ""
echo "¡Disfruta explorando exoplanetas! 🪐"