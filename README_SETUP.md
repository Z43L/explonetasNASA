# Exoplanet Archivist - Configuración del Entorno

Este documento explica cómo configurar el entorno de desarrollo para Exoplanet Archivist.

## Requisitos Previos

- macOS o Linux
- Conexión a internet para descargar dependencias
- Al menos 4GB de espacio en disco disponible

## Configuración Rápida

### 1. Inicializar Entorno de Conda

Ejecuta el script de inicialización automática:

```bash
./init_conda.sh
```

Este script:
- Instala Miniconda (si no está presente)
- Crea el entorno virtual `exo_env` con Python 3.10
- Instala todas las dependencias necesarias
- Configura PyTorch, ChromaDB, FastAPI y otras librerías

### 2. Verificar Configuración

Verifica que todo esté configurado correctamente:

```bash
./verify_conda.sh
```

Este script verifica:
- Que conda esté disponible
- Que el entorno `exo_env` exista
- Que todas las dependencias estén instaladas
- Que los módulos del proyecto se puedan importar

## Uso Diario

### Activar Entorno

En cada nueva sesión de terminal:

```bash
source ~/miniconda/etc/profile.d/conda.sh
conda activate exo_env
```

### Ejecutar la Aplicación

#### Despliegue Completo (Recomendado)
```bash
./script_mac.sh
```

#### Solo API
```bash
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

#### Ingesta Periódica de Datos
```bash
python ingest_periodic.py
```

#### API + Frontend
```bash
./run.sh
```

## Solución de Problemas

### El script `init_conda.sh` falla

1. Verifica que tengas permisos de escritura en `~/miniconda`
2. Si Miniconda ya existe, el script preguntará si quieres usar la instalación existente
3. Asegúrate de tener conexión a internet

### Dependencias faltantes

Si alguna dependencia falta después de la inicialización:

```bash
source ~/miniconda/etc/profile.d/conda.sh
conda activate exo_env
pip install <nombre_del_paquete>
```

### Problemas con ChromaDB

Si hay problemas con ChromaDB:

```bash
# Limpiar base de datos
rm -rf chroma_db/

# Reinstalar ChromaDB
pip uninstall chromadb -y
pip install chromadb==0.4.18
```

## Estructura del Proyecto

```
├── init_conda.sh          # Inicialización del entorno
├── verify_conda.sh        # Verificación de configuración
├── script_mac.sh          # Despliegue completo
├── run.sh                 # API + Frontend
├── ingest_periodic.py     # Ingesta periódica inteligente
├── src/                   # Código fuente
│   ├── agents/           # Agentes especializados
│   ├── api/              # API FastAPI
│   ├── database/         # Base de datos vectorial
│   └── config/           # Configuraciones
├── chroma_db/            # Base de datos vectorial
└── requirements.txt      # Dependencias Python
```

## Dependencias Principales

- **Python 3.10**: Entorno de ejecución
- **PyTorch**: Machine Learning
- **ChromaDB 0.4.18**: Base de datos vectorial
- **Sentence Transformers**: Embeddings de texto
- **FastAPI**: API web
- **Uvicorn**: Servidor ASGI
- **LangChain**: Framework de agentes

## Configuración de API Keys

Para funcionalidad completa, configura estas variables de entorno:

```bash
export NASA_API_KEY="tu_clave_de_nasa"
export OPENROUTER_API_KEY="tu_clave_de_openrouter"
```

Obtén las claves en:
- NASA API: https://api.nasa.gov/
- OpenRouter: https://openrouter.ai/