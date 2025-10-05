from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import numpy as np

class IndexType(Enum):
    """Tipos de índices soportados"""
    HNSW = "hnsw"
    IVF = "ivf"
    FLAT = "flat"

@dataclass
class IndexConfig:
    """Configuración de índices vectoriales"""
    index_type: IndexType
    space: str = "cosine"
    m: int = 16                    # HNSW: número de conexiones
    ef_construction: int = 200     # HNSW: parámetro de construcción
    ef_search: int = 50            # HNSW: parámetro de búsqueda
    nlist: int = 1000              # IVF: número de clusters
    nprobe: int = 10               # IVF: número de clusters a buscar

class VectorIndexManager:
    """
    Gestor de índices vectoriales para optimización de consultas.
    """
    
    def __init__(self, vector_db: 'ExoplanetVectorDatabase'):
        self.vector_db = vector_db
        self.current_index_config = None
    
    def optimize_for_exoplanet_queries(self, collection_size: int) -> IndexConfig:
        """
        Determina la configuración óptima de índices basada en el tamaño
        de la colección y patrones de consulta típicos.
        """
        if collection_size < 1000:
            # Colecciones pequeñas: índice FLAT para máxima precisión
            config = IndexConfig(
                index_type=IndexType.FLAT,
                space="cosine"
            )
        elif collection_size < 100000:
            # Colecciones medianas: HNSW balanceado
            config = IndexConfig(
                index_type=IndexType.HNSW,
                space="cosine",
                m=16,
                ef_construction=200,
                ef_search=50
            )
        else:
            # Colecciones grandes: HNSW optimizado para rendimiento
            config = IndexConfig(
                index_type=IndexType.HNSW,
                space="cosine",
                m=32,
                ef_construction=400,
                ef_search=100
            )
        
        self.current_index_config = config
        return config
    
    def create_optimized_index(self, vectors: np.ndarray, config: IndexConfig):
        """
        Crea un índice optimizado para el conjunto de vectores dado.
        
        Args:
            vectors: Vectores a indexar
            config: Configuración del índice
        """
        try:
            # ChromaDB crea índices automáticamente, pero podemos optimizar parámetros
            index_metadata = {
                "hnsw:space": config.space,
                "hnsw:M": config.m,
                "hnsw:ef_construction": config.ef_construction,
                "hnsw:ef_search": config.ef_search,
                "index_type": config.index_type.value
            }
            
            # Aplicar configuración de índice
            self.vector_db.collection.modify(metadata=index_metadata)
            
            self.vector_db.logger.info(
                f"Índice {config.index_type.value} optimizado creado con "
                f"{len(vectors)} vectores"
            )
            
        except Exception as e:
            self.vector_db.logger.error(f"Error creando índice optimizado: {e}")
            raise
    
    def get_index_performance_metrics(self) -> Dict[str, Any]:
        """
        Recopila métricas de rendimiento del índice actual.
        """
        try:
            collection_info = self.vector_db.collection.get()
            
            metrics = {
                "total_vectors": len(collection_info["ids"]) if collection_info["ids"] else 0,
                "index_type": self.vector_db.collection.metadata.get("index_type", "unknown"),
                "dimension": len(collection_info["embeddings"][0]) if collection_info["embeddings"] else 0,
                "space_metric": self.vector_db.collection.metadata.get("hnsw:space", "cosine"),
                "last_optimized": datetime.now().isoformat()
            }
            
            return metrics
            
        except Exception as e:
            self.vector_db.logger.error(f"Error obteniendo métricas de índice: {e}")
            return {}