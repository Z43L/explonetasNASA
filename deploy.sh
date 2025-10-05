#!/bin/bash

# Script de Despliegue Completo del Sistema de Exoplanetas
# Este script automatiza todo el proceso de despliegue incluyendo ingesta de datos

set -e  # Salir si hay algún error

echo "🚀 Iniciando Despliegue Completo del Sistema de Exoplanetas"
echo "=========================================================="

# Verificar que estamos en el directorio correcto
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Error: Ejecutar desde el directorio raíz del proyecto"
    exit 1
fi

# Verificar que existe el archivo .env
if [ ! -f ".env" ]; then
    echo "⚠️  Advertencia: No se encontró archivo .env"
    echo "Copiando .env.example como base..."
    cp .env.example .env
    echo "✏️  Edita el archivo .env con tus API keys antes de continuar"
    echo "   NASA_API_KEY=tu_clave_de_nasa"
    echo "   OPENROUTER_API_KEY=tu_clave_de_openrouter"
    read -p "¿Has configurado el archivo .env? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Configura el .env y vuelve a ejecutar el script"
        exit 1
    fi
fi

# Función de limpieza
cleanup() {
    echo "🧹 Limpiando contenedores anteriores..."
    docker-compose down -v 2>/dev/null || true
    docker system prune -f
}

# Función para esperar servicios
wait_for_services() {
    echo "⏳ Esperando que los servicios estén listos..."

    # Esperar ChromaDB
    echo "Esperando ChromaDB..."
    for i in {1..30}; do
        if curl -f http://localhost:8000/api/v1/heartbeat &>/dev/null; then
            echo "✅ ChromaDB listo"
            break
        fi
        sleep 2
    done

    # Esperar Redis
    echo "Esperando Redis..."
    for i in {1..15}; do
        if docker-compose exec -T redis-cache redis-cli ping &>/dev/null; then
            echo "✅ Redis listo"
            break
        fi
        sleep 1
    done
}

# Paso 1: Limpiar
cleanup

# Paso 2: Construir imágenes
echo "🔨 Construyendo imágenes Docker..."
docker-compose build --no-cache

# Paso 3: Iniciar servicios base
echo "🐳 Iniciando servicios base (ChromaDB y Redis)..."
docker-compose up -d vector-db redis-cache

# Paso 4: Esperar que los servicios estén listos
wait_for_services

# Paso 5: Ejecutar inicialización de base de datos
echo "🗄️ Inicializando base de datos..."
docker-compose run --rm api-server python scripts/init_database.py

# Paso 6: Ejecutar ingesta masiva de datos
echo "🌌 Ejecutando ingesta masiva de datos..."
echo "Esto puede tomar varios minutos..."
docker-compose run --rm api-server python scripts/mass_data_ingestion.py

# Paso 7: Verificar que todo esté funcionando
echo "🔍 Verificando despliegue..."
docker-compose run --rm api-server python scripts/health_check.py

# Paso 8: Mostrar estadísticas finales
echo "📊 Estadísticas finales de la base de datos:"
docker-compose run --rm api-server python scripts/monitor_ingestion.py --once

# Paso 9: Iniciar el sistema completo
echo "🎯 Iniciando sistema completo..."
docker-compose up -d

echo ""
echo "🎉 ¡Despliegue completado exitosamente!"
echo ""
echo "📋 Servicios disponibles:"
echo "  🌐 API Server: http://localhost:8080"
echo "  🗄️  ChromaDB: http://localhost:8000"
echo "  🗂️  Redis: localhost:6379"
echo ""
echo "📊 Para monitorear la ingesta: docker-compose run --rm api-server python scripts/monitor_ingestion.py"
echo "🔍 Para verificar salud: docker-compose run --rm api-server python scripts/health_check.py"
echo "📝 Para ver logs: docker-compose logs -f"
echo ""
echo "🛑 Para detener: docker-compose down"