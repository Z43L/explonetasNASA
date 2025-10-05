from dataclasses import dataclass
from typing import Dict, Optional
import os
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

@dataclass
class NASAAPIConfig:
    """Configuración para las APIs de la NASA"""
    
    # NASA Exoplanet Archive API - TAP endpoint
    exoplanet_archive_base_url: str = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
    
    # NASA NeoWS API (Near Earth Objects)
    neows_base_url: str = "https://api.nasa.gov/neo/rest/v1"
    
    # JPL Small-Body Database API
    sbdb_base_url: str = "https://ssd-api.jpl.nasa.gov/sbdb.api"
    
    # API Key (obtener en: https://api.nasa.gov/)
    api_key: Optional[str] = None
    
    # Configuración de rate limiting
    requests_per_hour: int = 1000
    request_timeout: int = 30
    
    def __post_init__(self):
        if self.api_key is None:
            self.api_key = os.getenv("NASA_API_KEY", "DEMO_KEY")
        
        if self.api_key == "DEMO_KEY":
            print("⚠️  Usando API Key de demostración. Las solicitudes pueden ser limitadas.")
    
    @property
    def exoplanet_archive_params(self) -> Dict[str, str]:
        """Parámetros por defecto para Exoplanet Archive"""
        return {
            "format": "json",
            "api_key": self.api_key
        }
    
    @property
    def neows_params(self) -> Dict[str, str]:
        """Parámetros por defecto para NeoWS"""
        return {
            "api_key": self.api_key
        }

# Configuración global
nasa_config = NASAAPIConfig()