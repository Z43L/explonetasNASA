#!/bin/bash

# Script para verificar que el entorno de conda esté correctamente configurado
# para Exoplanet Archivist

set -e

# Configurar colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

echo "🔍 Verificando configuración del entorno de conda..."

# Verificar que conda esté disponible
if ! command -v conda &> /dev/null; then
    print_error "Conda no está disponible en el PATH"
    print_status "Ejecuta: ./init_conda.sh"
    exit 1
fi

print_success "Conda está disponible"

# Verificar que el entorno exo_env existe
if ! conda env list | grep -q "^exo_env "; then
    print_error "El entorno 'exo_env' no existe"
    print_status "Ejecuta: ./init_conda.sh"
    exit 1
fi

print_success "Entorno 'exo_env' existe"

# Activar entorno y verificar dependencias
print_status "Activando entorno y verificando dependencias..."

# Configurar conda para el script
CONDA_DIR="$HOME/miniconda"
if [ -f "$CONDA_DIR/etc/profile.d/conda.sh" ]; then
    source "$CONDA_DIR/etc/profile.d/conda.sh"
fi

conda activate exo_env

# Verificar Python
PYTHON_VERSION=$(python --version 2>&1 | cut -d' ' -f2)
if [[ $PYTHON_VERSION == 3.10* ]]; then
    print_success "Python $PYTHON_VERSION"
else
    print_warning "Python version: $PYTHON_VERSION (recomendado: 3.10.x)"
fi

# Verificar dependencias críticas
check_import() {
    local package=$1
    local expected_version=$2

    if python -c "import $package; print('OK')" 2>/dev/null; then
        if [ -n "$expected_version" ]; then
            version=$(python -c "import $package; print($package.__version__)" 2>/dev/null || echo "unknown")
            if [[ $version == *"$expected_version"* ]]; then
                print_success "$package $version"
            else
                print_warning "$package $version (esperado: $expected_version)"
            fi
        else
            print_success "$package instalado"
        fi
    else
        print_error "$package no está instalado"
        return 1
    fi
}

echo
print_status "Verificando dependencias principales..."

# Dependencias críticas
check_import "torch" || exit 1
check_import "chromadb" "0.4.18" || exit 1
check_import "sentence_transformers" || exit 1
check_import "fastapi" || exit 1
check_import "uvicorn" || exit 1
check_import "numpy" || exit 1
check_import "pandas" || exit 1

echo
print_status "Verificando módulos del proyecto..."

# Verificar que se pueden importar los módulos del proyecto
if python -c "from src.agents.data_collector import CosmicArchivist; print('CosmicArchivist: OK')" 2>/dev/null; then
    print_success "CosmicArchivist disponible"
else
    print_error "No se puede importar CosmicArchivist"
    exit 1
fi

if python -c "from src.database.vector_db import ExoplanetVectorDatabase; print('ExoplanetVectorDatabase: OK')" 2>/dev/null; then
    print_success "ExoplanetVectorDatabase disponible"
else
    print_error "No se puede importar ExoplanetVectorDatabase"
    exit 1
fi

# Verificar que ChromaDB puede inicializarse
if python -c "
import chromadb
client = chromadb.Client()
print('ChromaDB: OK')
" 2>/dev/null; then
    print_success "ChromaDB funcional"
else
    print_error "ChromaDB no funciona correctamente"
    exit 1
fi

echo
print_success "✅ Verificación completada exitosamente!"
print_status ""
print_status "El entorno está listo para usar Exoplanet Archivist."
print_status "Para activar el entorno en nuevas sesiones:"
print_status "  source ~/miniconda/etc/profile.d/conda.sh"
print_status "  conda activate exo_env"
print_status ""
print_status "Para ejecutar la aplicación:"
print_status "  ./script_mac.sh    # Despliegue completo"
print_status "  python ingest_periodic.py    # Ingesta periódica"
print_status "  ./run.sh          # Ejecutar API + Frontend"