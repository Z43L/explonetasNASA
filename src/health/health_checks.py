import asyncio
import aiohttp
from typing import Dict, Any
import logging

class ProductionHealthChecker:
    """
    Sistema de verificación de salud para producción
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    async def perform_complete_health_check(self) -> Dict[str, Any]:
        """
        Verifica la salud completa del sistema en producción
        """
        try:
            # Verificar conectividad con todos los servicios
            services_to_check = [
                ("vector-db-service:8000", self._check_vector_database_health),
                ("api-service:8080", self._check_api_health),
                ("redis-service:6379", self._check_redis_health),
                ("postgres-service:5432", self._check_postgres_health)
            ]
            
            health_results = {}
            
            for service, check_func in services_to_check:
                try:
                    result = await check_func()
                    health_results[service] = result
                except Exception as e:
                    self.logger.error(f"Error verificando {service}: {e}")
                    health_results[service] = {"status": "unhealthy", "error": str(e)}
            
            # Determinar salud general del sistema
            all_healthy = all(
                result.get("status") == "healthy" 
                for result in health_results.values()
            )
            
            return {
                "system_health": "healthy" if all_healthy else "unhealthy",
                "timestamp": "2024-01-01T00:00:00Z",  # Usar datetime real en producción
                "services": health_results
            }
            
        except Exception as e:
            self.logger.error(f"Error en verificación de salud: {e}")
            return {"system_health": "unhealthy", "error": str(e)}
    
    async def _check_vector_database_health(self) -> Dict[str, Any]:
        """Verifica la salud de la base de datos vectorial"""
        try:
            async with aiohttp.ClientSession() as session:
                start_time = asyncio.get_event_loop().time()
                async with session.get("http://vector-db-service:8000/api/v1/health") as response:
                    response_time = asyncio.get_event_loop().time() - start_time
                    
                    if response.status == 200:
                        return {
                            "status": "healthy", 
                            "response_time": response_time,
                            "details": await response.json()
                        }
                    else:
                        return {
                            "status": "unhealthy",
                            "response_time": response_time,
                            "error": f"HTTP {response.status}"
                        }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
    
    async def _check_api_health(self) -> Dict[str, Any]:
        """Verifica la salud del API"""
        try:
            async with aiohttp.ClientSession() as session:
                start_time = asyncio.get_event_loop().time()
                async with session.get("http://api-service:8080/health") as response:
                    response_time = asyncio.get_event_loop().time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        return {
                            "status": data.get("status", "unknown"),
                            "response_time": response_time,
                            "details": data
                        }
                    else:
                        return {
                            "status": "unhealthy",
                            "response_time": response_time,
                            "error": f"HTTP {response.status}"
                        }
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}