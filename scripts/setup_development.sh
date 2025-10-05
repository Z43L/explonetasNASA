#!/bin/bash

# Script de configuración del entorno de desarrollo
set -e

echo "🚀 Configurando entorno de desarrollo para el Sistema de Exoplanetas..."

# Crear entorno virtual
echo "📦 Creando entorno virtual Python..."
python -m venv exoplanet_env
source exoplanet_env/bin/activate

# Actualizar pip
echo "📦 Actualizando pip..."
pip install --upgrade pip

# Instalar dependencias
echo "📦 Instalando dependencias Python..."
pip install -r requirements.txt

# Instalar dependencias de desarrollo
echo "📦 Instalando dependencias de desarrollo..."
pip install -r requirements-dev.txt

# Configurar variables de entorno
echo "🔧 Configurando variables de entorno..."
cp .env.example .env

echo "✅ Entorno de desarrollo configurado exitosamente"
echo "📝 Edita el archivo .env con tus configuraciones específicas"