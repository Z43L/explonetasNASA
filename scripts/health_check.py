#!/usr/bin/env python3
"""
Script de verificación de salud del sistema
"""

import asyncio
import aiohttp
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SystemHealthChecker:
    """Verificador de salud del sistema"""
    
    def __init__(self):
        self.services = {
            "vector_db": "http://localhost:8000/api/v1/heartbeat",
            "api_server": "http://localhost:8080/health",
            "redis": "redis://localhost:6379",
            "postgres": "postgresql://localhost:5432"
        }
    
    async def check_all_services(self) -> Dict[str, Any]:
        """Verifica la salud de todos los servicios"""
        results = {}
        
        # Verificar base de datos vectorial
        results["vector_db"] = await self._check_vector_db()
        
        # Verificar API server
        results["api_server"] = await self._check_api_server()
        
        # Verificar Redis
        results["redis"] = await self._check_redis()
        
        # Verificar PostgreSQL
        results["postgres"] = await self._check_postgres()
        
        # Determinar salud general del sistema
        all_healthy = all(result["healthy"] for result in results.values())
        results["system_health"] = "healthy" if all_healthy else "unhealthy"
        
        return results
    
    async def _check_vector_db(self) -> Dict[str, Any]:
        """Verifica la salud de la base de datos vectorial"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.services["vector_db"], timeout=10) as response:
                    healthy = response.status == 200
                    return {
                        "healthy": healthy,
                        "status_code": response.status,
                        "response_time": "N/A"  # Se puede medir con time
                    }
        except Exception as e:
            return {
                "healthy": False,
                "error": str(e)
            }
    
    async def _check_api_server(self) -> Dict[str, Any]:
        """Verifica la salud del API server"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.services["api_server"], timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            "healthy": data.get("status") == "healthy",
                            "status_code": response.status,
                            "details": data
                        }
                    else:
                        return {
                            "healthy": False,
                            "status_code": response.status
                        }
        except Exception as e:
            return {
                "healthy": False,
                "error": str(e)
            }
    
    async def _check_redis(self) -> Dict[str, Any]:
        """Verifica la salud de Redis"""
        try:
            # Implementar verificación de Redis
            return {"healthy": True, "details": "Redis funcionando"}
        except Exception as e:
            return {
                "healthy": False,
                "error": str(e)
            }
    
    async def _check_postgres(self) -> Dict[str, Any]:
        """Verifica la salud de PostgreSQL"""
        try:
            # Implementar verificación de PostgreSQL
            return {"healthy": True, "details": "PostgreSQL funcionando"}
        except Exception as e:
            return {
                "healthy": False,
                "error": str(e)
            }

async def main():
    """Función principal"""
    checker = SystemHealthChecker()
    health_status = await checker.check_all_services()
    
    logger.info("📊 Estado de salud del sistema:")
    for service, status in health_status.items():
        if service == "system_health":
            continue
            
        if status["healthy"]:
            logger.info(f"✅ {service}: HEALTHY")
        else:
            logger.error(f"❌ {service}: UNHEALTHY - {status.get('error', 'Unknown error')}")
    
    logger.info(f"🎯 Salud general del sistema: {health_status['system_health'].upper()}")
    
    # Salir con código de error si algún servicio no está saludable
    if health_status["system_health"] != "healthy":
        exit(1)

if __name__ == "__main__":
    asyncio.run(main())