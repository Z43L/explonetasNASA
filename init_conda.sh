#!/bin/bash

# Script para inicializar el entorno de conda para Exoplanet Archivist
# Este script configura Miniconda, crea el entorno virtual y instala dependencias

set -e  # Salir si hay algún error

echo "🐍 Inicializando entorno de conda para Exoplanet Archivist..."

# Función para verificar si un comando existe
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Configurar colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Función para imprimir mensajes coloreados
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Detectar sistema operativo
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
    MINICONDA_URL="https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
    MINICONDA_URL="https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh"
else
    print_error "Sistema operativo no soportado: $OSTYPE"
    exit 1
fi

print_status "Sistema operativo detectado: $OS"

# Verificar si conda ya está instalado
if command_exists conda; then
    print_success "Conda ya está instalado"
    CONDA_PATH=$(which conda)
    CONDA_DIR=$(dirname $(dirname $CONDA_PATH))
else
    # Verificar si Miniconda está instalado pero no en PATH
    if [ -d "$HOME/miniconda" ] && [ -f "$HOME/miniconda/bin/conda" ]; then
        print_success "Miniconda encontrado en $HOME/miniconda, agregando al PATH"
        export PATH="$HOME/miniconda/bin:$PATH"
        CONDA_DIR="$HOME/miniconda"
    else
        print_status "Instalando Miniconda..."

        # Verificar si el directorio de instalación ya existe
        if [ -d "$HOME/miniconda" ]; then
            print_warning "El directorio $HOME/miniconda ya existe"
            read -p "¿Quieres usar la instalación existente? (Y/n): " -n 1 -r
            echo
            if [[ $REPLY =~ ^[Nn]$ ]]; then
                print_status "Eliminando instalación existente..."
                rm -rf "$HOME/miniconda"
            else
                export PATH="$HOME/miniconda/bin:$PATH"
                CONDA_DIR="$HOME/miniconda"
                print_success "Usando instalación existente de Miniconda en $CONDA_DIR"
            fi
        fi

        # Instalar Miniconda si no existe el directorio
        if [ ! -d "$HOME/miniconda" ]; then
            if [ ! -f "miniconda.sh" ]; then
                print_status "Descargando Miniconda..."
                curl -fsSL $MINICONDA_URL -o miniconda.sh
            fi

            print_status "Instalando Miniconda..."
            bash miniconda.sh -b -p $HOME/miniconda

            export PATH="$HOME/miniconda/bin:$PATH"
            CONDA_DIR="$HOME/miniconda"
            print_success "Miniconda instalado en $CONDA_DIR"
        fi
    fi
fi

# Configurar PATH y inicializar conda
export PATH="$CONDA_DIR/bin:$PATH"

# Inicializar conda para el shell actual
if [ -f "$CONDA_DIR/etc/profile.d/conda.sh" ]; then
    source "$CONDA_DIR/etc/profile.d/conda.sh"
else
    print_error "No se pudo encontrar el script de inicialización de conda"
    exit 1
fi

# Aceptar términos de servicio de conda
print_status "Aceptando términos de servicio de conda..."
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main || true
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r || true

# Definir nombre del entorno
ENV_NAME="exo_env"
PYTHON_VERSION="3.10"

# Verificar si el entorno ya existe
if conda env list | grep -q "^$ENV_NAME "; then
    print_warning "El entorno '$ENV_NAME' ya existe"
    read -p "¿Quieres recrearlo? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_status "Eliminando entorno existente..."
        conda env remove -n $ENV_NAME -y
    else
        print_status "Usando entorno existente"
        conda activate $ENV_NAME
        print_success "Entorno conda inicializado correctamente"
        exit 0
    fi
fi

# Crear nuevo entorno conda
print_status "Creando entorno conda '$ENV_NAME' con Python $PYTHON_VERSION..."
conda create -n $ENV_NAME python=$PYTHON_VERSION -y

# Activar el entorno
print_status "Activando entorno '$ENV_NAME'..."
conda activate $ENV_NAME

# Verificar que el entorno se activó correctamente
if [[ "$CONDA_DEFAULT_ENV" != "$ENV_NAME" ]]; then
    print_error "No se pudo activar el entorno conda"
    exit 1
fi

print_success "Entorno conda '$ENV_NAME' creado y activado"

# Instalar dependencias principales con conda
print_status "Instalando dependencias principales con conda..."

# PyTorch y CUDA (versión CPU para compatibilidad)
print_status "Instalando PyTorch..."
conda install pytorch torchvision torchaudio cpuonly -c pytorch -y

# Dependencias científicas y de API
print_status "Instalando dependencias científicas..."
conda install -c conda-forge \
    numpy \
    pandas \
    scikit-learn \
    matplotlib \
    seaborn \
    jupyter \
    notebook \
    fastapi \
    uvicorn \
    requests \
    python-dotenv \
    pydantic \
    pydantic-settings \
    -y

# Instalar dependencias que requieren pip
print_status "Instalando dependencias adicionales con pip..."

# ChromaDB versión específica
pip install chromadb==0.4.18

# Sentence Transformers
pip install sentence-transformers

# Dependencias adicionales para el proyecto
pip install \
    aiohttp \
    beautifulsoup4 \
    lxml \
    python-multipart \
    openai \
    langchain \
    langchain-community \
    langchain-openai \
    backoff \
    streamlit \
    prometheus_client \
    aiofiles

# Instalar dependencias del proyecto si existe requirements.txt
if [ -f "requirements.txt" ]; then
    print_status "Instalando dependencias del proyecto..."
    pip install -r requirements.txt
fi

# Verificar instalación
print_status "Verificando instalación..."
python -c "
import sys
print(f'Python version: {sys.version}')
try:
    import torch
    print(f'PyTorch version: {torch.__version__}')
except ImportError as e:
    print(f'Error importing torch: {e}')
    sys.exit(1)

try:
    import chromadb
    print(f'ChromaDB version: {chromadb.__version__}')
except ImportError as e:
    print(f'Error importing chromadb: {e}')
    sys.exit(1)

try:
    import sentence_transformers
    print('Sentence Transformers: OK')
except ImportError as e:
    print(f'Error importing sentence_transformers: {e}')
    sys.exit(1)

try:
    import fastapi
    print(f'FastAPI version: {fastapi.__version__}')
except ImportError as e:
    print(f'Error importing fastapi: {e}')
    sys.exit(1)

print('Todas las dependencias principales instaladas correctamente!')
"

print_success "Entorno conda inicializado correctamente!"
print_status ""
print_status "Para activar el entorno en futuras sesiones, ejecuta:"
print_status "  conda activate $ENV_NAME"
print_status ""
print_status "O agrega lo siguiente a tu ~/.zshrc o ~/.bashrc:"
print_status "  export PATH=\"$CONDA_DIR/bin:\$PATH\""
print_status "  source \"$CONDA_DIR/etc/profile.d/conda.sh\""
print_status "  conda activate $ENV_NAME"