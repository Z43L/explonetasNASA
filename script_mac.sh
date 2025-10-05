#!/bin/bash

# Script para desplegar la API de Exoplanet Archivist localmente en macOS
# Este script instala dependencias, configura la base de datos vectorial y ejecuta la API

set -e  # Salir si hay algún error

echo "🚀 Iniciando despliegue de Exoplanet Archivist API en macOS..."

# Configurar PATH para Miniconda
export PATH="$HOME/miniconda/bin:$PATH"

# Inicializar conda en el script
source $HOME/miniconda/etc/profile.d/conda.sh

# Aceptar términos de servicio de conda
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main || true
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r || true

# Instalar Miniconda si no está
if ! command -v conda &> /dev/null; then
    echo "Instalando Miniconda..."
    curl -fsSL https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh -o miniconda.sh
    bash miniconda.sh -b -p $HOME/miniconda
    conda init zsh
    source ~/.zshrc
fi

# Crear entorno conda si no existe
ENV_NAME="exo_env"
if ! conda env list | grep -q "$ENV_NAME"; then
    echo "Creando entorno conda '$ENV_NAME'..."
    conda create -n $ENV_NAME python=3.10 -y
fi

# Activar entorno
echo "Activando entorno conda..."
conda activate $ENV_NAME

# Instalar dependencias con conda (incluyendo PyTorch)
echo "Instalando dependencias de Python..."
conda install pytorch torchvision torchaudio -c pytorch -y
conda install -c conda-forge fastapi uvicorn openai numpy requests pydantic-settings -y

# Instalar chromadb y sentence-transformers con pip para versiones compatibles
pip uninstall chromadb -y
pip install chromadb==0.4.18 sentence-transformers

# Navegar al directorio del proyecto (asumiendo que el script se ejecuta desde el directorio raíz)
cd "$(dirname "$0")"

# Ingestar datos iniciales
echo "📥 Ingestando datos iniciales en la base de datos vectorial..."
./ingest_data.sh

# Configurar ingesta periódica (opcional)
read -p "¿Quieres configurar ingesta automática diaria? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "⏰ Configurando ingesta periódica..."
    bash setup_periodic_ingest.sh
fi

# Configurar la base de datos vectorial (ChromaDB en local)
echo "Configurando base de datos vectorial..."
# La ingesta ya configuró ChromaDB

# Ejecutar la API
echo "Ejecutando la API..."
# Matar procesos que usen el puerto 8000
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

echo "✅ API desplegada exitosamente. Accede a http://localhost:8000/docs para la documentación."