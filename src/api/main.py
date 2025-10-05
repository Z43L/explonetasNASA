"""
API Principal del Exoplanet Archivist

Esta es la aplicación FastAPI principal que combina todos los endpoints
de la API del sistema de archivado de exoplanetas.
"""

from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
import os

# Importar componentes de la API
try:
    from .natural_language_api import NaturalLanguageAPI, SimpleQueryProcessor, SimpleResponseGenerator
    nl_api_available = True
except ImportError:
    nl_api_available = False

try:
    from ..health.health_checks import ProductionHealthChecker
    health_available = True
except ImportError:
    health_available = False

try:
    from ..database.vector_db import ExoplanetVectorDatabase
    from ..database.query_engine import AdvancedQueryEngine
    from ..database.vector_operations import VectorOperations
    from ..database.metadata_manager import MetadataManager
    db_available = True
except ImportError:
    db_available = False

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI principal
app = FastAPI(
    title="Exoplanet Archivist API",
    description="API REST para consultas inteligentes sobre exoplanetas usando procesamiento de lenguaje natural y búsqueda vectorial",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar componentes
try:
    # Componentes de procesamiento de lenguaje natural
    if nl_api_available:
        query_processor = SimpleQueryProcessor()
        response_generator = SimpleResponseGenerator()
        nl_api = NaturalLanguageAPI(query_processor, response_generator)
    else:
        nl_api = None

    # Componentes de base de datos y consultas
    if db_available:
        vector_db = ExoplanetVectorDatabase()
        vector_ops = VectorOperations(vector_db)
        metadata_mgr = MetadataManager(vector_db)
        query_engine = AdvancedQueryEngine(vector_ops, metadata_mgr)
    else:
        vector_db = vector_ops = metadata_mgr = query_engine = None

    # Componentes de salud del sistema
    if health_available:
        health_checker = ProductionHealthChecker()
    else:
        health_checker = None

except Exception as e:
    logger.error(f"Error inicializando componentes de la API: {e}")
    # Usar stubs para que la API siga funcionando
    if nl_api_available:
        query_processor = SimpleQueryProcessor()
        response_generator = SimpleResponseGenerator()
        nl_api = NaturalLanguageAPI(query_processor, response_generator)
    else:
        nl_api = None
    health_checker = None
    vector_db = vector_ops = metadata_mgr = query_engine = None

# Configurar rutas de la API de lenguaje natural
if nl_api:
    nl_api.setup_api_routes(app)

# Endpoints adicionales
@app.get("/")
async def root() -> Dict[str, Any]:
    """Endpoint raíz con información básica del sistema"""
    return {
        "message": "Bienvenido al Exoplanet Archivist API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "query": "/api/query"
        }
    }

@app.get("/api/health")
async def system_health() -> Dict[str, Any]:
    """Verificación completa de salud del sistema"""
    try:
        if health_checker:
            health_status = await health_checker.perform_complete_health_check()
            return health_status
        else:
            return {
                "system_health": "unknown",
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "services": {},
                "note": "Health checker not initialized"
            }
    except Exception as e:
        logger.error(f"Error en health check: {e}")
        return {
            "system_health": "error",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "error": str(e)
        }

@app.get("/api/stats")
async def system_stats() -> Dict[str, Any]:
    """Estadísticas del sistema y base de datos"""
    try:
        # Obtener estadísticas de la base de datos vectorial
        db_stats = await vector_db.get_collection_stats() if hasattr(vector_db, 'get_collection_stats') else {}

        return {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "database": db_stats,
            "system": {
                "python_version": f"{os.sys.version_info.major}.{os.sys.version_info.minor}",
                "platform": os.sys.platform
            }
        }
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {e}")
        raise HTTPException(status_code=500, detail=f"Error obteniendo estadísticas: {e}")

@app.get("/api/search")
async def search_exoplanets(
    q: str = Query(..., description="Término de búsqueda"),
    limit: int = Query(10, description="Número máximo de resultados", ge=1, le=100),
    collection: str = Query("exoplanets", description="Colección a buscar")
) -> Dict[str, Any]:
    """Búsqueda básica de exoplanetas por texto"""
    try:
        # Realizar búsqueda vectorial básica
        if hasattr(vector_ops, 'search_similar'):
            results = await vector_ops.search_similar(q, n_results=limit, collection_name=collection)
            return {
                "query": q,
                "results": results,
                "total": len(results),
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        else:
            return {
                "query": q,
                "results": [],
                "total": 0,
                "note": "Search functionality not available",
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
    except Exception as e:
        logger.error(f"Error en búsqueda: {e}")
        raise HTTPException(status_code=500, detail=f"Error en búsqueda: {e}")

# Manejador de errores global
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Manejador global de excepciones"""
    logger.error(f"Error no manejado: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": str(exc),
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    )

# Evento de startup
@app.on_event("startup")
async def startup_event():
    """Evento ejecutado al iniciar la aplicación"""
    logger.info("🚀 Iniciando Exoplanet Archivist API")

# Evento de shutdown
@app.on_event("shutdown")
async def shutdown_event():
    """Evento ejecutado al detener la aplicación"""
    logger.info("🛑 Deteniendo Exoplanet Archivist API")