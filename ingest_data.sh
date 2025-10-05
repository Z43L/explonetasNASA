#!/bin/bash

# Script para ejecutar la ingesta inicial de datos en la base de datos vectorial

echo "🔄 Ejecutando ingesta inicial de datos..."

# Activar entorno conda
source $HOME/miniconda/etc/profile.d/conda.sh
conda activate exo_env

# Ejecutar script de ingesta
python ingest_initial_data.py

echo "✅ Ingesta completada."