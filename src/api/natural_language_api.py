from fastapi import FastAPI, HTTPException, Query
from typing import Dict, List, Any, Optional
from pydantic import BaseModel
import logging
from datetime import datetime
# Cargar configuración OpenAI/OpenRouter desde .env al inicio
from src.config.openai_config import openai_config

class NaturalLanguageQuery(BaseModel):
    """Modelo para consultas en lenguaje natural"""
    query: str
    user_id: Optional[str] = None

class NaturalLanguageAPI:
    """
    API REST para consultas en lenguaje natural sobre exoplanetas.
    """
    
    def __init__(self, query_processor, 
                 response_generator):
        self.query_processor = query_processor
        self.response_generator = response_generator
        self.logger = logging.getLogger(__name__)
    
    def setup_api_routes(self, app: FastAPI):
        """Configura las rutas de la API"""
        
        @app.post("/api/query")
        async def process_natural_language_query(query: NaturalLanguageQuery) -> Dict[str, Any]:
            """Endpoint principal para consultas en lenguaje natural"""
            try:
                # Procesar consulta
                analysis = await self.query_processor.process_natural_language_query(query.query)
                
                # Generar respuesta
                response = self.response_generator.generate_natural_language_response(
                    query.query,
                    analysis
                )
                return response
                
            except Exception as e:
                self.logger.error(f"Error en API de consulta: {e}")
                raise HTTPException(status_code=500, detail=f"Error procesando consulta: {e}")
    
    def _validate_user_authentication(self, user_id: Optional[str]):
        """Valida la autenticación del usuario"""
        if not user_id:
            raise HTTPException(status_code=401, detail="Autenticación requerida")
    
    def get_system_health(self) -> Dict[str, Any]:
        """Endpoint para verificar salud del sistema"""
        try:
            return {
                "status": "ok",
                "timestamp": datetime.utcnow().isoformat() + "Z",
            }
        except Exception as e:
            self.logger.error(f"Error verificando salud del sistema: {e}")
            return {"status": "error", "detail": str(e)}

# Clases stub mínimas para que la API funcione sin dependencias externas
class SimpleQueryProcessor:
    async def process_natural_language_query(self, query: str) -> Dict[str, Any]:
        return {
            "intent": "unknown",
            "confidence": 0.0,
            "entities": {},
            "required_actions": [],
            "scientific_context": "",
        }

class SimpleResponseGenerator:
    def generate_natural_language_response(self, query: str, analysis: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "query": query,
            "analysis": analysis,
            "answer": "Consulta recibida y analizada",
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

# Crear y exponer la aplicación FastAPI
app = FastAPI(title="Exoplanet NL API")
_api = NaturalLanguageAPI(SimpleQueryProcessor(), SimpleResponseGenerator())
_api.setup_api_routes(app)

@app.get("/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat() + "Z"}