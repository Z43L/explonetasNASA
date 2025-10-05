#!/bin/bash

# Script de inicio para el sistema de exoplanetas

echo "🚀 Iniciando Sistema de Base de Datos Vectorial de Exoplanetas..."

# Crear directorios necesarios
mkdir -p /app/logs /app/data /app/state

# Esperar a que los servicios dependientes estén listos
echo "Esperando servicios dependientes..."
sleep 15

# Verificar conectividad con la base de datos vectorial
echo "Verificando conectividad con ChromaDB..."
python scripts/health_check.py --service vector-db

# Inicializar base de datos si no se ha hecho antes
INIT_FLAG="/app/.db_initialized"
if [ ! -f "$INIT_FLAG" ]; then
    echo "🗄️ Inicializando base de datos..."
    python scripts/init_database.py

    if [ $? -eq 0 ]; then
        echo "✅ Inicialización de base de datos completada"
        touch "$INIT_FLAG"
    else
        echo "❌ Error en inicialización de base de datos"
        exit 1
    fi
else
    echo "ℹ️ Base de datos ya inicializada, saltando..."
fi

# Verificar conectividad con Redis (si está disponible)
echo "Verificando conectividad con Redis..."
python scripts/health_check.py --service redis || echo "Redis no disponible, continuando..."

# Ejecutar ingesta masiva de datos si no se ha hecho antes
INGESTION_FLAG="/app/.ingestion_complete"
if [ ! -f "$INGESTION_FLAG" ]; then
    echo "🌌 Ejecutando Ingesta Masiva de Datos Inicial..."
    python scripts/mass_data_ingestion.py

    if [ $? -eq 0 ]; then
        echo "✅ Ingesta masiva completada exitosamente"
        touch "$INGESTION_FLAG"
    else
        echo "❌ Error en la ingesta masiva, pero continuando con el inicio..."
    fi
else
    echo "ℹ️ Ingesta masiva ya completada anteriormente, saltando..."
fi

# Iniciar agentes especializados en background
echo "Iniciando Archivista Cósmico..."
python src/agents/data_collector.py &

echo "Iniciando Traductor Universal..."
python src/agents/data_preprocessor.py &

# Pequeña pausa para que los agentes se inicialicen
sleep 5

# Iniciar servidor principal
echo "Iniciando API Server..."
exec python src/api/main.py