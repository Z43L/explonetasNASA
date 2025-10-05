#!/bin/bash

# Script de prueba para verificar configuración de Docker
# Este script verifica que todo esté configurado correctamente sin iniciar servicios

set -e

echo "🧪 Verificando configuración de Exoplanet Archivist..."

# Verificar Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado"
    exit 1
fi
echo "✅ Docker está instalado"

# Verificar Docker Compose
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose no está disponible"
    exit 1
fi
echo "✅ Docker Compose está disponible"

# Verificar archivos necesarios
files=("docker-compose.yml" "Dockerfile" "Dockerfile.frontend" ".env" "start.sh")
for file in "${files[@]}"; do
    if [ ! -f "$file" ]; then
        echo "❌ Falta archivo: $file"
        exit 1
    fi
done
echo "✅ Todos los archivos necesarios están presentes"

# Verificar configuración de Docker Compose
if command -v docker-compose &> /dev/null; then
    docker-compose config > /dev/null
else
    docker compose config > /dev/null
fi
echo "✅ Configuración de Docker Compose es válida"

# Verificar que las claves API estén configuradas (no valores por defecto)
if grep -q "your_nasa_api_key_here\|your_openrouter_api_key_here\|tu_openai_api_key_aqui" .env; then
    echo "⚠️  ADVERTENCIA: Las claves API parecen tener valores por defecto"
    echo "   Asegúrate de configurar NASA_API_KEY y OPENROUTER_API_KEY en .env"
fi

# Verificar permisos del script de inicio
if [ ! -x "start.sh" ]; then
    echo "❌ El script start.sh no tiene permisos de ejecución"
    exit 1
fi
echo "✅ Script de inicio tiene permisos correctos"

echo ""
echo "🎉 ¡Configuración verificada correctamente!"
echo ""
echo "Para iniciar la aplicación completa, ejecuta:"
echo "   ./start.sh"
echo ""
echo "Servicios que se iniciarán:"
echo "   • Vector Database (ChromaDB): http://localhost:8000"
echo "   • API Backend: http://localhost:8080"
echo "   • Frontend: http://localhost:3000"
echo "   • Redis: localhost:6379"
echo "   • PostgreSQL: localhost:5432"