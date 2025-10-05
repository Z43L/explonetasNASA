#!/bin/bash

# Script de desarrollo con Docker
# Este script monta el código fuente para desarrollo en vivo

set -e

echo "🚀 Iniciando modo desarrollo con Docker..."

# Verificar configuración
if [ ! -f .env ]; then
    echo "❌ Archivo .env no encontrado. Ejecuta ./test-setup.sh primero."
    exit 1
fi

# Crear directorios necesarios
mkdir -p logs data

# Iniciar servicios con mounts para desarrollo
echo "🐳 Iniciando servicios en modo desarrollo..."

if command -v docker-compose &> /dev/null; then
    docker-compose -f docker-compose.dev.yml up --build -d
else
    docker compose -f docker-compose.dev.yml up --build -d
fi

echo ""
echo "🎉 ¡Modo desarrollo iniciado!"
echo ""
echo "📁 El código está montado en vivo - los cambios se reflejarán automáticamente"
echo "🌐 Accede a la aplicación en: http://localhost:3000"
echo ""
echo "🛑 Para detener: docker-compose down (o docker compose down)"
echo "📝 Para ver logs: docker-compose logs -f"