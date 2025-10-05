# Arquitectura Agentica - Exoplanet Archivist

## Visión General

El sistema Exoplanet Archivist implementa una arquitectura completamente agentica para el análisis autónomo de datos astronómicos. Cuatro agentes especializados colaboran de manera coordinada para recolectar, procesar, analizar y responder consultas sobre exoplanetas y objetos del sistema solar.

## Arquitectura General

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  MissionDirector │───▶│ CosmicArchivist  │───▶│UniversalTranslator│───▶│SimilarityDetective│
│                 │    │                  │    │                 │    │                 │
│ • Interpretación │    │ • Recolección    │    │ • Preprocesamiento│    │ • Análisis      │
│ • Coordinación  │    │   de datos       │    │ • Normalización  │    │   de similitud │
│ • Síntesis      │    │ • APIs NASA      │    │ • Ingeniería     │    │ • Clustering    │
└─────────────────┘    └──────────────────┘    └─────────────────┘    └─────────────────┘
```

## Agentes Especializados

### 1. CosmicArchivist (Recolector Cósmico)

**Responsabilidades:**
- Recolección autónoma de datos astronómicos desde múltiples fuentes NASA
- Implementación de muestreo aleatorio para diversidad de datos
- Manejo robusto de errores y rate limiting
- Persistencia de estado entre ejecuciones

**APIs Integradas:**
- **NASA Exoplanet Archive**: Base de datos completa de exoplanetas confirmados
- **NASA NeoWS**: Objetos cercanos a la Tierra (NEOs)
- **JPL Small-Body Database**: Cuerpos menores del sistema solar

**Características Técnicas:**
- Arquitectura asíncrona con aiohttp
- Rate limiting automático (1000 requests/hora)
- Muestreo aleatorio configurable (500-1500 planetas por ejecución)
- Recuperación automática de fallos con backoff exponencial

**Ejemplo de Uso:**
```python
from src.agents.data_collector import CosmicArchivist
from src.agents.nasa_api_client import NASAAPIConfig, NASAEndpoint

config = NASAAPIConfig(
    base_urls={
        NASAEndpoint.EXOPLANET_ARCHIVE: "https://exoplanetarchive.ipac.caltech.edu/TAP/sync",
        NASAEndpoint.NEO_WSS: "https://api.nasa.gov/neo/rest/v1",
        NASAEndpoint.SBDB: "https://ssd-api.jpl.nasa.gov/sbdb.api"
    },
    api_key="YOUR_NASA_API_KEY"
)

archivist = CosmicArchivist(config)

async def collect_data():
    async with archivist.nasa_client:
        planets, metrics = await archivist.collect_daily_updates()
        print(f"Recolectados {len(planets)} objetos astronómicos")
        return planets
```

### 2. UniversalTranslator (Traductor Universal)

**Responsabilidades:**
- Preprocesamiento y normalización de datos astronómicos
- Ingeniería de características basada en principios físicos
- Detección y manejo de valores atípicos
- Conversión de unidades y escalado de características

**Funcionalidades Clave:**
- **Normalización**: MinMax, Standard, Robust scaling
- **Imputación**: KNN, Iterative, Simple imputation
- **Ingeniería de Características**: Cálculo de índices de habitabilidad, gravedad superficial, ratios masa-estrella
- **Detección de Anomalías**: Isolation Forest para identificación de outliers

**Características Derivadas:**
- `surface_gravity`: Gravedad superficial del planeta
- `habitability_index`: Índice de habitabilidad basado en temperatura y tamaño
- `star_planet_mass_ratio`: Ratio masa estrella/planeta
- `orbital_velocity`: Velocidad orbital estimada

**Ejemplo de Uso:**
```python
from src.agents.data_preprocessor import UniversalTranslator, PreprocessingConfig

config = PreprocessingConfig(
    normalization_method="robust",
    imputation_strategy="knn",
    min_data_completeness=0.6
)

translator = UniversalTranslator(config)

# Procesar datos crudos
processed_data = translator.preprocess_exoplanet_data(raw_planets)
normalized_features = translator.normalize_features(processed_data)
```

### 3. SimilarityDetective (Detective de Similitudes)

**Responsabilidades:**
- Análisis de similitud entre exoplanetas usando embeddings vectoriales
- Clustering automático para identificación de grupos naturales
- Detección de anomalías y puntos de interés
- Búsqueda semántica y recomendación de planetas similares

**Algoritmos Implementados:**
- **Similitud**: Coseno, Euclidiana, Manhattan
- **Clustering**: DBSCAN, K-Means, Agglomerative
- **Detección de Anomalías**: Isolation Forest, Local Outlier Factor

**Métricas de Similitud:**
- Similitud física (masa, radio, temperatura)
- Similitud orbital (período, excentricidad)
- Similitud estelar (tipo espectral, masa, temperatura)

**Ejemplo de Uso:**
```python
from src.agents.similarity_detective import SimilarityDetective
from src.database.vector_db import ExoplanetVectorDatabase

vector_db = ExoplanetVectorDatabase()
detective = SimilarityDetective(vector_db)

# Encontrar planetas similares
similar_planets = await detective.find_similar_planets(
    target_planet="Kepler-452b",
    top_k=10,
    similarity_threshold=0.8
)

# Detectar clusters
clusters = await detective.detect_clusters(
    algorithm="dbscan",
    eps=0.3,
    min_samples=5
)

# Identificar anomalías
anomalies = await detective.detect_anomalies(
    method="isolation_forest",
    contamination=0.05
)
```

### 4. MissionDirector (Director de la Misión)

**Responsabilidades:**
- Interpretación de consultas en lenguaje natural
- Diseño y ejecución de planes de análisis complejo
- Coordinación de múltiples agentes especializados
- Síntesis de respuestas coherentes y contextuales

**Capacidades de Interpretación:**
- **Búsqueda por Similitud**: "Encuéntrame planetas similares a la Tierra"
- **Análisis de Clusters**: "Agrupa los exoplanetas por características físicas"
- **Detección de Anomalías**: "Identifica planetas inusuales en el catálogo"
- **Información del Sistema**: "Estado actual del sistema de análisis"

**Flujo de Ejecución:**
1. **Análisis de Intención**: Clasificación automática de la consulta
2. **Planificación**: Diseño de estrategia de ejecución
3. **Coordinación**: Orquestación de agentes especializados
4. **Síntesis**: Combinación de resultados en respuesta coherente

**Ejemplo de Uso:**
```python
from src.agents.mission_director import MissionDirector

director = MissionDirector(vector_db=vector_db)

# Procesar consulta compleja
response = await director.process_query(
    "Encuéntrame exoplanetas rocosos con temperaturas similares a la Tierra, "
    "ordenados por su potencial de habitabilidad"
)

print(response)
```

## Configuración y Setup

### Variables de Entorno
```bash
# NASA API Key (obtén en https://api.nasa.gov/)
export NASA_API_KEY="your_api_key_here"

# OpenRouter API (para MissionDirector)
export OPENROUTER_API_KEY="your_openrouter_key"

# Configuración de base de datos vectorial
export CHROMA_DB_PATH="./chroma_db"
```

### Inicialización del Sistema
```python
from src.agents.mission_director import MissionDirector
from src.database.vector_db import ExoplanetVectorDatabase
from src.agents.data_collector import CosmicArchivist
from src.agents.nasa_api_client import NASAAPIConfig, NASAEndpoint

# Configurar APIs de NASA
nasa_config = NASAAPIConfig(
    base_urls={
        NASAEndpoint.EXOPLANET_ARCHIVE: "https://exoplanetarchive.ipac.caltech.edu/TAP/sync",
        NASAEndpoint.NEO_WSS: "https://api.nasa.gov/neo/rest/v1",
        NASAEndpoint.SBDB: "https://ssd-api.jpl.nasa.gov/sbdb.api"
    }
)

# Inicializar componentes
vector_db = ExoplanetVectorDatabase()
archivist = CosmicArchivist(nasa_config)
director = MissionDirector(vector_db=vector_db)
```

## Casos de Uso Típicos

### 1. Análisis de Habitabilidad
```python
# Encontrar planetas potencialmente habitables
habitable_planets = await director.process_query(
    "Planetas con temperaturas entre 0°C y 50°C, "
    "masas entre 0.5 y 2 masas terrestres, "
    "y órbitas en zona habitable"
)
```

### 2. Detección de Anomalías
```python
# Identificar exoplanetas inusuales
anomalies = await director.process_query(
    "Encuéntrame exoplanetas que no siguen las tendencias normales "
    "de masa vs radio o período orbital vs distancia"
)
```

### 3. Clustering y Clasificación
```python
# Agrupar exoplanetas por características similares
planet_groups = await director.process_query(
    "Clasifica todos los exoplanetas en grupos naturales "
    "basados en sus propiedades físicas y orbitales"
)
```

### 4. Búsqueda por Similitud
```python
# Encontrar análogos de planetas conocidos
earth_analogs = await director.process_query(
    "Planetas más similares a la Tierra en términos de "
    "tamaño, masa, temperatura y distancia a su estrella"
)
```

## Monitoreo y Métricas

### Métricas de Rendimiento
- **Latencia de Respuesta**: Tiempo promedio de procesamiento de consultas
- **Tasa de Éxito**: Porcentaje de consultas procesadas exitosamente
- **Cobertura de Datos**: Porcentaje de planetas con datos completos
- **Precisión de Similitud**: Accuracy de recomendaciones de planetas similares

### Logging y Debugging
```python
import logging
logging.basicConfig(level=logging.INFO)

# Los agentes registran automáticamente:
# - Operaciones de recolección de datos
# - Procesamiento de características
# - Consultas de similitud
# - Errores y excepciones
```

## Extensibilidad

### Agregar Nuevas APIs de Datos
```python
# Extender NASAAPIClient para nuevas fuentes
class ExtendedNASAClient(NASAAPIClient):
    async def collect_space_telescopes(self):
        # Implementar recolección de datos de telescopios espaciales
        pass
```

### Nuevos Algoritmos de Análisis
```python
# Extender SimilarityDetective
class AdvancedSimilarityDetective(SimilarityDetective):
    def advanced_clustering(self):
        # Implementar algoritmos de clustering avanzados
        pass
```

## Troubleshooting

### Problemas Comunes

**Error de Rate Limiting:**
- Solución: El sistema automáticamente respeta límites de API
- Verificación: Revisar logs para mensajes de "rate limit"

**Datos Incompletos:**
- Solución: UniversalTranslator maneja valores faltantes
- Verificación: Configurar `min_data_completeness` según necesidad

**Búsquedas Lentas:**
- Solución: Optimizar índices vectoriales
- Verificación: Monitorear tiempos de respuesta de vector_db

**Errores de API:**
- Solución: Sistema de reintentos automático
- Verificación: Logs muestran fallos y recuperaciones

## Contribución

Para contribuir con nuevos agentes o funcionalidades:

1. Seguir el patrón de diseño agentica establecido
2. Implementar logging y monitoreo apropiados
3. Agregar tests unitarios y de integración
4. Actualizar esta documentación
5. Seguir las guías de estilo del proyecto

## Referencias

- [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/)
- [NASA NeoWS API](https://api.nasa.gov/neo)
- [JPL Small-Body Database](https://ssd-api.jpl.nasa.gov/)
- [Chroma Vector Database](https://www.trychroma.com/)
- [LangChain Framework](https://www.langchain.com/)</content>
<parameter name="filePath">/Users/davidmoreno/Downloads/exo/AGENTS_DOCUMENTATION.md