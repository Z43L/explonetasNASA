import aiohttp
import asyncio
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime, timedelta
from dataclasses import dataclass
import backoff
from enum import Enum

class NASAEndpoint(Enum):
    """Endpoints de la NASA soportados por el sistema"""
    EXOPLANET_ARCHIVE = "exoplanet_archive"
    NEO_WSS = "neo_ws"
    SBDB = "sbdb"

@dataclass
class NASAAPIConfig:
    """Configuración especializada para APIs de la NASA"""
    base_urls: Dict[NASAEndpoint, str]
    api_key: str
    rate_limit_per_hour: int = 1000
    max_retries: int = 3
    timeout_seconds: int = 30
    user_agent: str = "ExoplanetVectorSystem/1.0 (science@example.org)"

class NASAAPIClient:
    """
    Cliente especializado para interactuar con las APIs de la NASA.
    Implementa rate limiting, reintentos y manejo robusto de errores.
    """
    
    def __init__(self, config: NASAAPIConfig):
        self.config = config
        self.session: Optional[aiohttp.ClientSession] = None
        self.logger = logging.getLogger(__name__)
        self.request_timestamps: List[datetime] = []
        
    async def __aenter__(self):
        """Context manager para gestión automática de sesión"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.config.timeout_seconds),
            headers={'User-Agent': self.config.user_agent}
        )
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Limpieza de recursos"""
        if self.session:
            await self.session.close()
    
    async def _respect_rate_limit(self):
        """Respeta los límites de tasa de la API de la NASA"""
        now = datetime.now()
        hour_ago = now - timedelta(hours=1)
        
        # Filtrar solicitudes de la última hora
        self.request_timestamps = [
            ts for ts in self.request_timestamps if ts > hour_ago
        ]
        
        # Verificar si hemos excedido el límite
        if len(self.request_timestamps) >= self.config.rate_limit_per_hour:
            sleep_time = 3600 / self.config.rate_limit_per_hour
            self.logger.warning(
                f"Límite de tasa alcanzado, esperando {sleep_time:.2f}s"
            )
            await asyncio.sleep(sleep_time)
    
    @backoff.on_exception(
        backoff.expo,
        (aiohttp.ClientError, asyncio.TimeoutError),
        max_tries=3,
        max_time=60
    )
    async def make_request(self, endpoint: NASAEndpoint, 
                         params: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        """
        Realiza una solicitud robusta a la API de la NASA con manejo de errores.
        
        Args:
            endpoint: Endpoint específico de la NASA
            params: Parámetros de consulta
            
        Returns:
            Respuesta JSON parseada o None en caso de error
        """
        await self._respect_rate_limit()
        
        url = self._build_url(endpoint)
        params = params or {}
        params['format'] = 'json'
        
        if self.config.api_key:
            params['api_key'] = self.config.api_key
        
        try:
            self.logger.debug(f"Solicitando {endpoint.value} con parámetros: {params}")
            
            async with self.session.get(url, params=params) as response:
                self.request_timestamps.append(datetime.now())
                
                if response.status == 200:
                    data = await response.json()
                    self.logger.info(f"Solicitud exitosa a {endpoint.value}")
                    return data
                    
                elif response.status == 429:
                    self.logger.warning("Rate limit excedido, reintentando...")
                    raise aiohttp.ClientResponseError(
                        status=429,
                        message="NASA API rate limit exceeded"
                    )
                    
                elif response.status == 404:
                    self.logger.error(f"Endpoint no encontrado: {url}")
                    return None
                    
                else:
                    self.logger.error(
                        f"Error en API {endpoint.value}: {response.status} - {await response.text()}"
                    )
                    return None
                    
        except asyncio.TimeoutError:
            self.logger.warning(f"Timeout en solicitud a {endpoint.value}: {response.status}"
            )
            raise
            
        except aiohttp.ClientError as e:
            self.logger.error(f"Error de cliente en {endpoint.value}: {e}")
            raise
    
    def _build_url(self, endpoint: NASAEndpoint) -> str:
        """Construye la URL completa para el endpoint especificado"""
        base_url = self.config.base_urls.get(endpoint)
        if not base_url:
            raise ValueError(f"Endpoint no configurado: {endpoint}")
        
        # Agregar paths específicos por endpoint
        if endpoint == NASAEndpoint.NEO_WSS:
            return f"{base_url}/feed"
        elif endpoint == NASAEndpoint.SBDB:
            return f"{base_url}"
        else:
            return base_url