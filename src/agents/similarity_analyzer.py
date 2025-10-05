import numpy as np
from sklearn.cluster import DBSCAN, KMeans
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics.pairwise import cosine_similarity, euclidean_distances
from typing import List, Dict, Any, Tuple, Optional
import logging
from dataclasses import dataclass
from src.database.vector_db import ExoplanetVectorDatabase
from src.utils.monitoring import monitor_agent

@dataclass
class SimilarityConfig:
    """Configuración para análisis de similitud y clustering"""
    
    # Configuración de búsqueda por similitud
    similarity_metric: str = "cosine"  # "cosine", "euclidean", "manhattan"
    default_top_k: int = 10
    
    # Configuración de clustering
    clustering_algorithm: str = "dbscan"  # "dbscan", "kmeans"
    dbscan_eps: float = 0.3
    dbscan_min_samples: int = 2
    kmeans_clusters: int = 8
    
    # Configuración de detección de anomalías
    anomaly_contamination: float = 0.05
    anomaly_threshold: float = 0.95

class SimilarityDetective:
    """
    Agente especializado en análisis de similitud, clustering 
    y detección de anomalías en el espacio vectorial.
    """
    
    def __init__(self, vector_db: ExoplanetVectorDatabase, 
                 config: SimilarityConfig = None):
        self.vector_db = vector_db
        self.config = config or SimilarityConfig()
        self.logger = logging.getLogger(__name__)
        
        # Modelos de ML
        self.cluster_model = None
        self.anomaly_detector = None
        self.nearest_neighbors = None
        
        self._initialize_models()
    
    def _initialize_models(self):
        """Inicializa modelos de machine learning"""
        # Configurar modelo de clustering
        if self.config.clustering_algorithm == "dbscan":
            self.cluster_model = DBSCAN(
                eps=self.config.dbscan_eps,
                min_samples=self.config.dbscan_min_samples
        )
        
        # Configurar modelo de vecinos más cercanos
        self.nearest_neighbors = NearestNeighbors(
            n_neighbors=self.config.default_top_k,
            metric=self.config.similarity_metric
        )
    
    @monitor_agent("similarity_detective")
    def find_similar_planets(self, query_vector: np.ndarray, 
                           top_k: Optional[int] = None,
                           filters: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        Encuentra los planetas más similares al vector de consulta.
        
        Args:
            query_vector: Vector de características del planeta de consulta
            top_k: Número de resultados a retornar
            filters: Filtros opcionales por metadatos
            
        Returns:
            Lista de planetas similares con scores de similitud
        """
        top_k = top_k or self.config.default_top_k
        
        self.logger.info(
            f"Buscando {top_k} planetas similares "
            f"(métrica: {self.config.similarity_metric})"
        )
        
        try:
            # Realizar búsqueda en la base de datos vectorial
            similar_planets = self.vector_db.find_similar_planets(
                query_vector=query_vector,
                n_results=top_k,
                filters=filters
            )
            
            # Enriquecer resultados con análisis adicional
            enriched_results = self._enrich_similarity_results(
                similar_planets, 
                query_vector
            )
            
            self.logger.info(f"Búsqueda completada: {len(enriched_results)} resultados")
            return enriched_results
            
        except Exception as e:
            self.logger.error(f"Error en búsqueda por similitud: {e}")
            return []
    
    def _enrich_similarity_results(self, results: List[Dict],
                                 query_vector: np.ndarray) -> List[Dict]:
        """Enriquece los resultados de similitud con análisis adicional"""
        enriched = []
        
        for result in results:
            planet_data = result['planet']
            similarity_score = result['similarity_score']
            
            # Calcular similitudes adicionales
            additional_metrics = self._calculate_additional_similarities(
                query_vector, 
                planet_data
            )
            
            # Crear resultado enriquecido
            enriched_result = {
                **planet_data,
                'similarity_score': similarity_score,
                'additional_metrics': additional_metrics,
                'cluster_analysis': self._analyze_cluster_membership(planet_data)
            }
            
            enriched.append(enriched_result)
        
        return enriched
    
    @monitor_agent("similarity_detective")
    def perform_cluster_analysis(self, vectors: np.ndarray) -> Dict[str, Any]:
        """
        Realiza análisis de clustering en el conjunto de vectores.
        
        Args:
            vectors: Array de vectores de características
            
        Returns:
            Resultados del análisis de clustering
        """
        self.logger.info(
            f"Realizando clustering en {len(vectors)} vectores "
            f"(algoritmo: {self.config.clustering_algorithm})"
        )
        
        try:
            # Ajustar modelo de clustering
            cluster_labels = self.cluster_model.fit_predict(vectors)
            
            # Analizar resultados
            cluster_analysis = self._analyze_clusters(vectors, cluster_labels)
            
            self.logger.info(
                f"Clustering completado: {len(cluster_analysis['cluster_summary'])} clusters encontrados"
            )
            
            return cluster_analysis
            
        except Exception as e:
            self.logger.error(f"Error en análisis de clustering: {e}")
            return {'error': str(e)}
    
    def _analyze_clusters(self, vectors: np.ndarray, 
                        cluster_labels: np.ndarray) -> Dict[str, Any]:
        """Analiza y caracteriza los clusters encontrados"""
        
        unique_clusters = np.unique(cluster_labels)
        cluster_summary = []
        
        for cluster_id in unique_clusters:
            if cluster_id == -1:  # Puntos de ruido en DBSCAN
                continue
                
            cluster_mask = cluster_labels == cluster_id
            cluster_vectors = vectors[cluster_mask]
            
            # Estadísticas del cluster
            cluster_stats = {
                'cluster_id': int(cluster_id),
                'size': len(cluster_vectors),
                'centroid': np.mean(cluster_vectors, axis=0).tolist(),
                'diameter': self._calculate_cluster_diameter(cluster_vectors),
                'average_similarity': self._calculate_average_similarity(cluster_vectors)
            }
            
            cluster_summary.append(cluster_stats)
        
        return {
            'cluster_labels': cluster_labels.tolist(),
            'cluster_summary': cluster_summary,
            'number_of_clusters': len([c for c in unique_clusters if c != -1]),
            'noise_points': np.sum(cluster_labels == -1)
        }
    
    @monitor_agent("similarity_detective")
    def detect_anomalous_planets(self, vectors: np.ndarray, 
                               metadata: List[Dict]) -> List[Dict[str, Any]]:
        """
        Detecta planetas anómalos en el conjunto de datos.
        
        Args:
            vectors: Vectores de características
            metadata: Metadatos correspondientes
            
        Returns:
            Lista de planetas anómalos con scores de anomalía
        """
        self.logger.info(f"Buscando planetas anómalos en {len(vectors)} vectores")
        
        try:
            # Entrenar detector de anomalías
            anomaly_scores = self.anomaly_detector.fit_predict(vectors)
            
            # Identificar anomalías
            anomalous_indices = np.where(anomaly_scores == -1)[0]
            
            anomalous_planets = []
            for idx in anomalous_indices:
                planet_data = {
                    **metadata[idx],
                    'anomaly_score': float(anomaly_scores[idx]),
                    'anomaly_reason': self._explain_anomaly(vectors[idx]),
                    'similar_neighbors': self.find_similar_planets(
                        vectors[idx], 
                        top_k=5
                    )
                }
                anomalous_planets.append(planet_data)
            
            self.logger.info(f"Detección de anomalías: {len(anomalous_planets)} encontradas")
            return anomalous_planets
            
        except Exception as e:
            self.logger.error(f"Error en detección de anomalías: {e}")
            return []
    
    def _explain_anomaly(self, vector: np.ndarray) -> str:
        """Genera explicación para un planeta anómalo"""
        # Esta es una implementación simplificada
        # En una implementación real, se usaría SHAP o LIME
        return "Planeta exhibe combinación inusual de características físicas"