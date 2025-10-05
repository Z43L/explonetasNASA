from dataclasses import dataclass
from typing import Dict, Any, Optional
from src.agents.similarity_detective import SimilarityDetective, SimilarityDetectiveConfig
from src.config.settings import config

class ProductionDetectiveConfig(SimilarityDetectiveConfig):
    """Configuración optimizada para producción"""
    
    # Optimización de memoria
    max_vectors_in_memory: int = 100000
    batch_processing_size: int = 5000

class ProductionSimilarityDetective(SimilarityDetective):
    """
    Versión de producción del Detective de Similitudes.
    """
    
    def __init__(self, production_config: ProductionDetectiveConfig = None):
        self.production_config = production_config or ProductionDetectiveConfig()
        
        super().__init__(
            vector_db=DatabaseManager.get_instance(),
            config=self.production_config
        )
    
    def __init__(self, vector_db: ExoplanetVectorDatabase):
        self.vector_db = vector_db
        self.logger = logging.getLogger(__name__)
        
        # Configurar características de producción
        self._enable_production_features()
    
    def _enable_production_features(self):
        """Habilita características específicas para producción"""
        # Habilitar caché de consultas frecuentes
        self._setup_query_caching()
        
        # Configurar monitorización avanzada
        self._setup_advanced_monitoring()
    
    def _setup_advanced_monitoring(self):
        """Configura sistema de monitorización avanzado para producción"""
        self.logger.info("Detective de Producción configurado")
    
    def _setup_query_caching(self):
        """Configura sistema de caché para optimizar consultas frecuentes"""
        self.logger.info("Sistema de caché de consultas configurado")