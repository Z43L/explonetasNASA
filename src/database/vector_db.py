import chromadb
import numpy as np
from typing import List, Dict, Optional, Any, Tuple
import logging
from datetime import datetime
import json
from pathlib import Path

from src.config.settings import config
from src.utils.monitoring import monitor_agent

class ExoplanetVectorDatabase:
    """
    Cliente especializado para la base de datos vectorial de exoplanetas.
    
    Características principales:
    - Gestión eficiente de embeddings multidimensionales
    - Búsqueda por similitud con múltiples métricas
    - Metadatos enriquecidos para análisis científico
    - Operaciones batch optimizadas
    - Persistencia y recuperación robustas
    """
    
    def __init__(self, persist_directory: str = "./chroma_db", collection_name: str = None):
        self.persist_directory = Path(persist_directory)
        self.collection_name = collection_name or config.database.collection_name
        self.logger = logging.getLogger(__name__)
        
        self.client = None
        self.collection = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Inicializa la base de datos y crea la colección si no existe"""
        try:
            # Usar la nueva API de ChromaDB
            self.client = chromadb.PersistentClient(path=str(self.persist_directory))
            
            # Verificar si la colección existe
            existing_collections = [col.name for col in self.client.list_collections()]
            
            if self.collection_name in existing_collections:
                self.collection = self.client.get_collection(self.collection_name)
                self.logger.info(f"Colección existente '{self.collection_name}' cargada")
            else:
                self.collection = self.client.create_collection(
                    name=self.collection_name,
                    metadata={
                        "hnsw:space": "cosine",  # Optimizado para similitud coseno
                        "description": "Base de datos vectorial de exoplanetas",
                        "created_at": datetime.now().isoformat(),
                        "version": "1.0.0"
                    }
                )
                self.logger.info(f"Nueva colección '{self.collection_name}' creada")
                
            self._create_indexes()
            
        except Exception as e:
            self.logger.error(f"Error inicializando base de datos: {e}")
            raise
    
    def _create_indexes(self):
        """Crea índices optimizados para consultas de exoplanetas"""
        # ChromaDB crea automáticamente índices HNSW
        # Podemos añadir metadatos de índice personalizados
        index_metadata = {
            "index_type": "HNSW",
            "space": "cosine",
            "description": "Base de datos vectorial de exoplanetas",
            "created_at": datetime.now().isoformat()
        }
        
        try:
            self.collection.modify(metadata=index_metadata)
            self.logger.info("Índices vectoriales configurados")
        except Exception as e:
            self.logger.warning(f"No se pudieron configurar metadatos de índice: {e}")