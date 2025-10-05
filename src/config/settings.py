from dataclasses import dataclass
from typing import Dict, Any
import os
from pathlib import Path

@dataclass
class AgentSettings:
    """Configuración de agentes especializados"""
    
    # Archivista Cósmico
    data_refresh_interval: int = 86400  # 24 horas en segundos
    max_retries: int = 3
    request_timeout: int = 30
    
    # Traductor Universal
    normalization_method: str = "minmax"  # "minmax", "standard", "robust"
    imputation_strategy: str = "knn"  # "knn", "mean", "median"
    
    # Detective de Similitudes
    similarity_metric: str = "cosine"  # "cosine", "euclidean", "manhattan"
    default_top_k: int = 10
    clustering_algorithm: str = "dbscan"  # "dbscan", "kmeans", "agglomerative"
    
    # Director de la Misión
    llm_model: str = "gpt-4"
    llm_temperature: float = 0.1
    max_concurrent_queries: int = 10

@dataclass
class LoggingSettings:
    """Configuración de logging"""
    
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file_path: str = "./logs/exoplanet_system.log"
    max_file_size: int = 100  # MB
    backup_count: int = 5
    
    def __post_init__(self):
        # Crear directorio de logs si no existe
        log_dir = Path(self.file_path).parent
        log_dir.mkdir(parents=True, exist_ok=True)

class Settings:
    """Configuración global de la aplicación"""
    
    def __init__(self):
        self.environment = os.getenv("ENVIRONMENT", "development")
        self.debug = os.getenv("DEBUG", "False").lower() == "true"
        
        # Inicializar configuraciones de componentes primero
        self.agents = AgentSettings()
        self.logging = LoggingSettings()
        
        # Configuraciones específicas por entorno
        if self.environment == "production":
            self._setup_production()
        elif self.environment == "staging":
            self._setup_staging()
        else:
            self._setup_development()
        
        # Validar configuración
        self._validate_settings()
    
    def _setup_development(self):
        """Configuración para entorno de desarrollo"""
        self.host = "localhost"
        self.port = 8000
        self.logging.level = "DEBUG"
    
    def _setup_staging(self):
        """Configuración para entorno de staging"""
        self.host = "0.0.0.0"
        self.port = 8000
        self.logging.level = "INFO"
    
    def _setup_production(self):
        """Configuración para entorno de producción"""
        self.host = "0.0.0.0"
        self.port = 8000
        self.logging.level = "WARNING"
        self.agents.max_concurrent_queries = 50
    
    def _validate_settings(self):
        """Valida la configuración"""
        required_env_vars = []
        
        # NASA API key solo requerida en producción
        if self.environment == "production":
            required_env_vars.append("NASA_API_KEY")
        
        for var in required_env_vars:
            if os.getenv(var) is None:
                raise ValueError(f"Variable de entorno requerida no encontrada: {var}")

# Instancia global de configuración
settings = Settings()
config = settings  # Alias para compatibilidad