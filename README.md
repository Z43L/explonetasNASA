# Exoplanet Archivist 🪐

Un sistema completo para el análisis y visualización de datos d## � Controles

- **ENTER**: Activar barra de búsqueda
- **← →**: Navegar entre planetas (con animación de rotación)
- **ESC**: Cerrar barra de búsqueda
- **Rueda del mouse**: Zoom in/out
- **Click y arrastra**: Rotar vista 3D

## 🪐 Planetas incluidos

1. **TRAPPIST-1e**: Planeta terrestre potencialmente habitable
2. **Kepler-452b**: "Primo de la Tierra" en zona habitable
3. **HD 209458 b**: Gigante gaseoso con atmósfera detectable

## 📊 Servicios y Monitoreo

### Servicios Disponibles

- **Frontend (React):** http://localhost:3000
- **API Backend (FastAPI):** http://localhost:8080
- **Documentación API:** http://localhost:8080/docs
- **Vector DB (ChromaDB):** http://localhost:8000
- **Redis Cache:** localhost:6379
- **PostgreSQL:** localhost:5432

### Comandos Útiles

```bash
# Ver logs de todos los servicios
docker-compose logs -f

# Ver logs de un servicio específico
docker-compose logs -f api-server

# Detener todos los servicios
docker-compose down

# Reconstruir y reiniciar
docker-compose up --build -d

# Acceder a un contenedor
docker-compose exec api-server bash
``` usando IA y visualización 3D.

## 🚀 Inicio Rápido con Docker (Recomendado)

### Prerrequisitos

- Docker y Docker Compose instalados
- Claves API de NASA y OpenRouter

### Configuración

1. **Clona el repositorio:**
   ```bash
   git clone <repository-url>
   cd exo
   ```

2. **Configura las variables de entorno:**
   ```bash
   cp .env.example .env
   # Edita .env con tus claves API reales
   ```

3. **Ejecuta la aplicación:**
   ```bash
   ./start.sh
   ```

### Verificar Configuración

Antes de iniciar, puedes verificar que todo esté configurado correctamente:

```bash
./test-setup.sh
```

Este script verifica:
- Docker y Docker Compose instalados
- Archivos de configuración presentes
- Configuración de Docker Compose válida
- Permisos de ejecución correctos

¡Eso es todo! La aplicación estará disponible en:
- **Frontend:** http://localhost:3000
- **API Backend:** http://localhost:8080
- **Documentación API:** http://localhost:8080/docs

## 🏗️ Arquitectura

La aplicación consta de varios servicios:

- **Frontend (React + Three.js):** Visualización 3D interactiva de exoplanetas
- **API Backend (FastAPI):** API REST para datos y análisis
- **Vector Database (ChromaDB):** Almacenamiento de embeddings para búsqueda semántica
- **Redis:** Cache para mejorar rendimiento
- **PostgreSQL:** Base de datos relacional para metadatos

## � API REST

La API REST proporciona acceso programático a todas las funcionalidades del sistema. Para documentación completa, consulta [API_DOCUMENTATION.md](./API_DOCUMENTATION.md).

### Endpoints Principales

- **POST** `/api/query` - Consultas en lenguaje natural
- **GET** `/api/health` - Verificación de salud del sistema
- **GET** `/api/search` - Búsqueda básica de exoplanetas
- **GET** `/api/stats` - Estadísticas del sistema

### Ejemplo de Uso

```python
import requests

# Consulta en lenguaje natural
response = requests.post(
    "http://localhost:8080/api/query",
    json={"query": "Show me Earth-like planets within 50 light years"}
)
print(response.json())
```

### Documentación Interactiva

- **Swagger UI:** http://localhost:8080/docs
- **ReDoc:** http://localhost:8080/redoc

## �🛠️ Desarrollo Local (Alternativo)

### Opción 1: Desarrollo Completo con Docker

Para desarrollo con mounts en vivo (cambios automáticos):

```bash
./dev.sh
```

### Opción 2: Desarrollo Nativo

Si prefieres desarrollo nativo sin Docker:

#### Backend
```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar API
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8080
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 🌟 Características

- **Visualización 3D inmersiva**: Explora planetas en un entorno completamente 3D
- **Modelos procedurales**: Cada planeta se genera basado en sus características reales de la NASA
- **Navegación intuitiva**: Usa las flechas del teclado para navegar entre planetas
- **Búsqueda por voz**: Presiona ENTER para activar la búsqueda de planetas
- **Información detallada**: Datos científicos superpuestos en tiempo real
- **Interfaz minimalista**: Diseño limpio y moderno enfocado en la experiencia inmersiva

## � Controles

- **ENTER**: Activar barra de búsqueda
- **← →**: Navegar entre planetas (con animación de rotación)
- **ESC**: Cerrar barra de búsqueda
- **Rueda del mouse**: Zoom in/out
- **Click y arrastra**: Rotar vista 3D

## 🪐 Planetas incluidos

1. **TRAPPIST-1e**: Planeta terrestre potencialmente habitable
2. **Kepler-452b**: "Primo de la Tierra" en zona habitable
3. **HD 209458 b**: Gigante gaseoso con atmósfera detectable

## 🚀 Instalación y ejecución

### Prerrequisitos

- Node.js 18+
- Python 3.8+
- npm o yarn

### Instalación

```bash
# Clonar el repositorio
git clone <repository-url>
cd exoplanet-explorer

# Instalar dependencias del backend
pip install -r requirements.txt

# Instalar dependencias del frontend
cd frontend
npm install
cd ..
```

### Ejecución

```bash
# Ejecutar tanto frontend como backend
./run.sh

# O ejecutar por separado:
# Terminal 1 - Backend
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 - Frontend
cd frontend && npm run dev
```

### Acceder

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000

## 🏗️ Arquitectura

- **Frontend**: React 18 + TypeScript + Three.js + Framer Motion
- **Backend**: FastAPI + Python
- **Base de datos**: Vector database para búsqueda semántica
- **Datos**: NASA Exoplanet Archive

## � Desarrollo

### Estructura del proyecto

```
├── frontend/          # Aplicación React
│   ├── src/
│   │   ├── components/    # Componentes React
│   │   ├── types/         # Definiciones TypeScript
│   │   └── App.tsx        # Componente principal
├── src/               # Backend Python
│   ├── api/           # API FastAPI
│   ├── agents/        # Agentes de IA
│   └── database/      # Base de datos vectorial
└── scripts/           # Scripts de utilidad
```

### Comandos útiles

```bash
# Frontend
cd frontend
npm run dev          # Desarrollo
npm run build        # Build de producción
npm run preview      # Vista previa

# Backend
python -m uvicorn src.api.main:app --reload

# Docker
docker-compose up    # Ejecutar con Docker
```

## 🛠️ Tecnologías

- **React 18** con TypeScript
- **Three.js** y React Three Fiber para 3D
- **Framer Motion** para animaciones
- **FastAPI** para el backend
- **ChromaDB** para base de datos vectorial
- **Docker** para despliegue

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT.

```bash
# Construir e iniciar servicios
docker-compose up -d

# Verificar que esté funcionando
curl http://localhost:8080/health
```

## 📊 Ingesta de Datos

El sistema incluye una ingesta masiva automática de datos al iniciar:

### Colecciones Disponibles

- **exoplanets**: Exoplanetas confirmados del NASA Exoplanet Archive
- **near_earth_objects**: Objetos cercanos a la Tierra (NEO)
- **comets**: Cometas de la Small-Body Database
- **planetary_systems**: Sistemas planetarios completos
- **mission_data**: Datos de misiones espaciales

### Monitoreo de Ingesta

```bash
# Ver progreso en tiempo real
docker-compose run --rm api-server python scripts/monitor_ingestion.py

# Ver estadísticas una vez
docker-compose run --rm api-server python scripts/monitor_ingestion.py --once
```

## 🔧 Desarrollo Local

### Servicios de Desarrollo

```bash
# Iniciar solo servicios externos
docker-compose -f docker-compose.dev.yml up -d

# Ejecutar ingesta local
python scripts/mass_data_ingestion.py
```

### Scripts Disponibles

- `scripts/mass_data_ingestion.py`: Ingesta masiva de datos
- `scripts/init_database.py`: Inicialización de base de datos
- `scripts/health_check.py`: Verificación de salud del sistema
- `scripts/monitor_ingestion.py`: Monitoreo de progreso

## 🏗️ Arquitectura

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   NASA APIs     │    │   OpenRouter    │    │   ChromaDB      │
│                 │    │   (GPT-4)       │    │   Vector DB     │
│ • Exoplanets    │    │                 │    │                 │
│ • NEO           │    │ • NLP Analysis  │    │ • Embeddings    │
│ • Comets        │    │ • Query Proc.   │    │ • Similarity    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   API Server    │
                    │                 │
                    │ • Mission Dir.  │
                    │ • Data Collect. │
                    │ • NLP Engine    │
                    └─────────────────┘
```

## 📡 API Endpoints

### Consultas de Exoplanetas

```bash
# Consulta en lenguaje natural
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Encuentra planetas similares a TRAPPIST-1e"}'
```

### Estadísticas del Sistema

```bash
# Health check
curl http://localhost:8080/health

# Estadísticas de base de datos
curl http://localhost:8080/stats
```

## 🔍 Consultas de Ejemplo

- "Encuentra planetas en la zona habitable con masa similar a la Tierra"
- "Muestra exoplanetas descubiertos en los últimos 6 meses"
- "¿Cuáles son los planetas más parecidos a Venus?"
- "Busca sistemas planetarios con múltiples planetas rocosos"

## 📈 Monitoreo y Logs

### Logs del Sistema

```bash
# Ver logs de todos los servicios
docker-compose logs -f

# Logs específicos
docker-compose logs -f api-server
docker-compose logs -f vector-db
```

### Métricas

- **Prometheus**: Métricas de rendimiento en `/metrics`
- **Health Checks**: Verificación automática de servicios
- **Logging Estructurado**: Logs JSON con niveles configurables

## 🛠️ Configuración Avanzada

### Variables de Entorno

| Variable | Descripción | Default |
|----------|-------------|---------|
| `NASA_API_KEY` | API Key de NASA | Requerida |
| `OPENROUTER_API_KEY` | API Key de OpenRouter | Requerida |
| `ENVIRONMENT` | Entorno (development/production) | development |
| `VECTOR_DB_HOST` | Host de ChromaDB | vector-db |
| `REDIS_HOST` | Host de Redis | redis-cache |

### Configuración de Modelo IA

```env
OPENROUTER_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.1
OPENAI_MAX_TOKENS=2000
OPENAI_REQUEST_TIMEOUT=30
```

## 🚦 Solución de Problemas

### Problemas Comunes

1. **Error de API Keys**
   ```bash
   # Verificar variables de entorno
   docker-compose exec api-server env | grep API_KEY
   ```

2. **Base de datos no inicializada**
   ```bash
   # Reinicializar base de datos
   docker-compose run --rm api-server python scripts/init_database.py
   ```

3. **Ingesta fallida**
   ```bash
   # Reintentar ingesta
   docker-compose run --rm api-server python scripts/mass_data_ingestion.py
   ```

### Debug Mode

```bash
# Ejecutar con debug
docker-compose up --scale api-server=0
docker-compose run --rm api-server python scripts/mass_data_ingestion.py
```

## 📚 Documentación Adicional

- [NASA APIs Documentation](https://api.nasa.gov/)
- [OpenRouter Models](https://openrouter.ai/models)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [LangChain Documentation](https://python.langchain.com/)

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

---

**⭐ Si te gusta este proyecto, ¡dale una estrella!**