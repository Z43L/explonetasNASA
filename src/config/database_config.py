from dataclasses import dataclass
from typing import Dict, Any
import os

@dataclass
class ChromaDBConfig:
    """Configuración para ChromaDB"""
    
    # Configuración de conexión
    host: str = "localhost"
    port: int = 8000
    collection_name: str = "exoplanets"
    
    # Configuración de persistencia
    persist_directory: str = "./chroma_db"
    persist_interval: int = 300  # segundos
    
    # Configuración de índices
    index_type: str = "hnsw"  # "hnsw", "ivf", "flat"
    distance_metric: str = "cosine"  # "cosine", "l2", "ip"
    
    # Configuración de rendimiento
    batch_size: int = 100
    max_connection_pool: int = 20
    
    def __post_init__(self):
        # Usar variables de entorno si están disponibles
        self.host = os.getenv("VECTOR_DB_HOST", self.host)
        self.port = int(os.getenv("VECTOR_DB_PORT", self.port))
        self.collection_name = os.getenv("VECTOR_DB_COLLECTION", self.collection_name)
        self.persist_directory = os.getenv("VECTOR_DB_PERSIST_DIR", self.persist_directory)
    
    @property
    def connection_string(self) -> str:
        """String de conexión para ChromaDB"""
        return f"http://{self.host}:{self.port}"
    
    @property
    def client_settings(self) -> Dict[str, Any]:
        """Configuración del cliente ChromaDB"""
        return {
            "chroma_db_impl": "duckdb+parquet",
            "persist_directory": self.persist_directory,
            "anonymized_telemetry": False
        }
    
    @property
    def collection_metadata(self) -> Dict[str, Any]:
        """Metadatos de la colección"""
        return {
            "hnsw:space": self.distance_metric,
            "description": "Base de datos vectorial de exoplanetas de la NASA",
            "dimension": 512,
            "index_type": self.index_type
        }

# Configuración global
chroma_config = ChromaDBConfig()