from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum

class Environment(Enum):
    """Entornos de despliegue soportados"""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"

@dataclass
class EnvironmentConfig:
    """Configuración específica por entorno"""
    name: Environment
    api_base_url: str
    database_url: str
    vector_db_url: str
    redis_url: str

class DeploymentStrategy:
    """
    Estrategia de despliegue que define cómo se implementa 
    el sistema en diferentes ambientes.
    """
    
    def __init__(self):
        self.configs = self._define_environment_configs()
    
    def _define_environment_configs(self) -> Dict[Environment, EnvironmentConfig]:
        """Define la configuración para cada entorno"""
        return {
            Environment.DEVELOPMENT: EnvironmentConfig(
                name=Environment.DEVELOPMENT,
                api_base_url="http://localhost:8000",
                database_url="postgresql://localhost:5432/exoplanet_dev",
                vector_db_url="http://localhost:8000",
                redis_url="redis://localhost:6379"
            ),
            Environment.STAGING: EnvironmentConfig(
                name=Environment.STAGING,
                api_base_url="https://staging.exoplanet-system.nasa.gov",
                database_url="postgresql://postgres.staging:5432/exoplanet_staging",
                vector_db_url="http://vector-db.staging:8000",
                redis_url="redis://redis.staging:6379"
            ),
            Environment.PRODUCTION: EnvironmentConfig(
                name=Environment.PRODUCTION,
                api_base_url="https://api.exoplanet-system.nasa.gov",
                database_url="postgresql://postgres.production:5432/exoplanet_prod",
                vector_db_url="http://vector-db.production:8000",
                redis_url="redis://redis.production:6379"
            )
        }
    
    def get_environment_config(self, env: Environment) -> EnvironmentConfig:
        """Obtiene configuración para un entorno específico"""
        return self.configs.get(env, self.configs[Environment.DEVELOPMENT])