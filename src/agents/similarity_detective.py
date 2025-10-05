import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging

from src.database.vector_db import ExoplanetVectorDatabase
from src.agents.similarity_engine import SimilarityEngine, SimilarityMetric
from src.agents.cluster_engine import ClusterEngine, ClusteringConfig, ClusteringAlgorithm
from src.utils.monitoring import monitor_agent

@dataclass
class SimilarityDetectiveConfig:
    """Configuración completa para el Detective de Similitudes"""
    
    # Configuración de similitud
    similarity_metric: SimilarityMetric = SimilarityMetric.COSINE
    default_k: int = 10
    clustering_algorithm: ClusteringAlgorithm = ClusteringAlgorithm.DBSCAN
    anomaly_detection_method: str = "isolation_forest"  # "isolation_forest", "local_outlier_factor"
    
    # Configuración de clustering
    dbscan_eps: float = 0.3
    dbscan_min_samples: int = 2
    kmeans_n_clusters: int = 8
    
    # Umbrales de análisis
    similarity_threshold: float = 0.85
    anomaly_threshold: float = 0.95

class SimilarityDetective:
    """
    Agente especializado en análisis de similitud, clustering 
    y detección de anomalías.
    
    Características principales:
    - Búsqueda por similitud con múltiples métricas
    - Detección de clusters naturales
    - Identificación de puntos anómalos
    """
    
    def __init__(self, 
                 vector_db: ExoplanetVectorDatabase,
                 config: SimilarityDetectiveConfig = None):
        self.vector_db = vector_db
        self.config = config or SimilarityDetectiveConfig()
        
        # Inicializar motores especializados
        self.similarity_engine = SimilarityEngine(metric=self.config.similarity_metric)
        
        # Configurar motor de clustering
        clustering_config = ClusteringConfig(
            algorithm=self.config.clustering_algorithm,
            eps=self.config.dbscan_eps,
            min_samples=self.config.dbscan_min_samples
        )
        
        self.logger = logging.getLogger(__name__)
        self._setup_analysis_engines()
    
    def _setup_analysis_engines(self):
        """Configura todos los motores de análisis"""
        self.logger.info("Inicializando Detective de Similitudes...")
        
        # Estado del análisis
        self.analysis_history: List[Dict] = []
        self.current_clusters: Optional[Dict] = None
        
    @monitor_agent("similarity_detective")
    def find_similar_planets(self, 
                           query_vector: np.ndarray, 
                           top_k: Optional[int] = None,
                           filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        Encuentra los planetas más similares al vector de consulta.
        
        Args:
            query_vector: Vector de características del planeta de consulta
            top_k: Número de resultados a retornar
            filters: Filtros opcionales por metadatos
            
        Returns:
            Lista de planetas similares con scores de similitud y análisis contextual"
        """
        try:
            # Realizar búsqueda por similitud vectorial
            similar_planets = self.vector_db.find_similar_planets(
                query_vector=query_vector,
                n_results=top_k or self.config.default_k,
                filters=filters
            )
            
            # Enriquecer resultados con análisis de contexto
            enriched_results = self._enrich_similarity_results(similar_planets, query_vector)
            
            self.logger.info(f"Búsqueda completada: {len(enriched_results)} resultados")
            
            return enriched_results
            
        except Exception as e:
            self.logger.error(f"Error en búsqueda por similitud: {e}")
            return []
    
    def _enrich_similarity_results(self, results: List[Dict], 
                                 query_vector: np.ndarray) -> List[Dict]:
        """Enriquece los resultados con análisis de contexto científico"""
        enriched = []
        
        for result in results:
            # Calcular métricas de similitud adicionales
            additional_metrics = self._calculate_additional_similarities(
                query_vector, 
                result['planet']
            )
            
            # Crear resultado enriquecido
            enriched_result = {
                **result,
                'contextual_analysis': self._provide_contextual_analysis(result, query_vector)
            }
            
            enriched.append(enriched_result)
        
        return enriched
    
    @monitor_agent("similarity_detective")
    def perform_comprehensive_clustering(self, 
                                        vectors: np.ndarray, 
                                        method: str = "dbscan") -> Dict[str, Any]:
        """
        Realiza análisis de clustering comprehensivo.
        
        Args:
            vectors: Array de vectores de características
            
        Returns:
            Análisis completo de clustering con interpretación científica"
        """
        self.logger.info(f"Realizando clustering en {len(vectors)} vectores")
        
        try:
            # Seleccionar algoritmo de clustering
            if method == "dbscan":
                clustering_config = ClusteringConfig(
                    algorithm=ClusteringAlgorithm.DBSCAN,
                    eps=self.config.dbscan_eps,
                    min_samples=self.config.dbscan_min_samples
            )
            
            # Realizar clustering
            cluster_analysis = self.cluster_engine.perform_clustering(vectors)
            
            # Analizar significacia científica de los clusters
            scientific_insights = self._extract_scientific_insights(cluster_analysis)
            
            return cluster_analysis
            
        except Exception as e:
            self.logger.error(f"Error en clustering comprehensivo: {e}")
            return {}
    
    def detect_anomalous_planets(self, 
                                vectors: np.ndarray, 
                                threshold: Optional[float] = None) -> List[Dict[str, Any]]:
        """
        Detecta planetas anómalos en el conjunto de datos"""
        self.logger.info(f"Buscando planetas anómalos en {len(vectors)} vectores")
        
        try:
            # Configurar detector de anomalías
            if self.config.anomaly_detection_method == "isolation_forest":
                return self._detect_using_isolation_forest(vectors, threshold or self.config.anomaly_threshold)
            
            # Identificar anomalías
            anomalous_indices = self._identify_anomalies(vectors, threshold or self.config.anomaly_threshold)
            
            anomalous_planets = []
            for idx in anomalous_indices:
                planet_data = self._get_planet_by_index(idx, vectors)
            anomalous_planets.append(anomalous_planets)
            
            self.logger.info(f"Detección de anomalías: {len(anomalous_planets)} encontradas")
            
            return anomalous_planets
            
        except Exception as e:
            self.logger.error(f"Error en detección de anomalías: {e}")
            return []
    
    def _detect_using_isolation_forest(self, vectors: np.ndarray, 
                                       threshold: float) -> List[int]:
        """Identifica índices de vectores anómalos"""
        try:
            from sklearn.ensemble import IsolationForest
            
            # Configurar Isolation Forest
            iso_forest = IsolationForest(
                contamination=threshold,
                random_state=42
            )
            
            anomaly_scores = iso_forest.fit_predict(vectors)
            
            # Filtrar por umbral
            return np.where(anomaly_scores == -1)[0].tolist()
            
        except Exception as e:
            self.logger.error(f"Error usando Isolation Forest: {e}")
            return []
    
    def _get_planet_by_index(self, index: int, vectors: np.ndarray) -> Dict[str, Any]:
        """Obtiene datos del planeta por su índice"""
        # En una implementación real, aquí se accedería a los metadatos
        return {}