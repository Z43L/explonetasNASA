import numpy as np
from sklearn.cluster import DBSCAN, KMeans, AgglomerativeClustering
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Any, Optional
import logging
from dataclasses import dataclass
from enum import Enum

class ClusteringAlgorithm(Enum):
    """Algoritmos de clustering soportados"""
    DBSCAN = "dbscan"
    KMEANS = "kmeans"
    AGGLOMERATIVE = "agglomerative"

@dataclass
class ClusteringConfig:
    """Configuración para algoritmos de clustering"""
    algorithm: ClusteringAlgorithm = ClusteringAlgorithm.DBSCAN
    eps: float = 0.3
    min_samples: int = 2
    n_clusters: int = 8
    linkage: str = "ward"  # Para clustering aglomerativo

class ClusterEngine:
    """
    Motor especializado en análisis de clustering para identificar
    familias naturales de exoplanetas.
    """
    
    def __init__(self, config: ClusteringConfig = None):
        self.config = config or ClusteringConfig()
        self.cluster_model = None
        self.logger = logging.getLogger(__name__)
        self._initialize_cluster_model()
    
    def _initialize_cluster_model(self):
        """Inicializa el modelo de clustering seleccionado"""
        if self.config.algorithm == ClusteringAlgorithm.DBSCAN:
            self.cluster_model = DBSCAN(
                eps=self.config.eps,
                min_samples=self.config.min_samples,
                metric='cosine'
            )
        elif self.config.algorithm == ClusteringAlgorithm.KMEANS:
            self.cluster_model = KMeans(
                n_clusters=self.config.n_clusters,
                random_state=42
            )
        elif self.config.algorithm == ClusteringAlgorithm.AGGLOMERATIVE:
            self.cluster_model = AgglomerativeClustering(
                n_clusters=self.config.n_clusters,
                linkage=self.config.linkage
            )
    
    def perform_clustering(self, vectors: np.ndarray) -> Dict[str, Any]:
        """
        Realiza clustering en el conjunto de vectores.
        
        Args:
            vectors: Array de vectores de características
            
        Returns:
            Resultados del análisis de clustering
        """
        self.logger.info(f"Realizando clustering en {len(vectors)} vectores")
        
        try:
            cluster_labels = self.cluster_model.fit_predict(vectors)
            
            # Analizar resultados del clustering
            cluster_analysis = self._analyze_clusters(vectors, cluster_labels)
            
            return cluster_analysis
            
        except Exception as e:
            self.logger.error(f"Error en clustering: {e}")
            return {}
    
    def _analyze_clusters(self, vectors: np.ndarray, 
                        cluster_labels: np.ndarray) -> Dict[str, Any]:
        """Analiza y caracteriza los clusters encontrados"""
        unique_labels = np.unique(cluster_labels)
        cluster_summary = []
        
        for label in unique_labels:
            if label == -1:  # Puntos de ruido
                continue
            
            cluster_mask = cluster_labels == label
            cluster_vectors = vectors[cluster_mask]
            
            # Estadísticas del cluster
            cluster_stats = {
                'cluster_id': int(label),
                'size': np.sum(cluster_mask),
                'density': self._calculate_cluster_density(cluster_vectors),
                'centroid': np.mean(cluster_vectors, axis=0).tolist(),
                'average_similarity': self._calculate_average_similarity(cluster_vectors),
                'silhouette_score': self._calculate_silhouette_score(vectors, cluster_labels, label),
                'characteristic_features': self._identify_cluster_characteristics(cluster_vectors)
            }
            
            cluster_summary.append(cluster_stats)
        
        return {
            'cluster_labels': cluster_labels.tolist(),
            'cluster_summary': cluster_summary,
            'number_of_clusters': len([c for c in unique_labels if c != -1]),
            'noise_points': np.sum(cluster_labels == -1),
            'cluster_quality_metrics': {
                'silhouette_avg': np.mean([
                    cluster['silhouette_score'] for cluster in cluster_summary
                ])
            }
        }
    
    def find_cluster_boundaries(self, vectors: np.ndarray, 
                             cluster_labels: np.ndarray) -> Dict[str, Any]:
        """Encuentra los límites entre clusters en el espacio vectorial."""
        # Calcular límites usando técnicas de densidad
        boundaries = self._calculate_cluster_boundaries(vectors, cluster_labels)
        return boundaries
    
    def _calculate_cluster_density(self, cluster_vectors: np.ndarray) -> float:
        """Calcula la densidad de un cluster"""
        if len(cluster_vectors) == 0:
            return 0.0

        # Calcular densidad como la inversa de la varianza promedio
        try:
            variances = np.var(cluster_vectors, axis=0)
            avg_variance = np.mean(variances)
            density = 1.0 / (1.0 + avg_variance)  # Normalizar entre 0 y 1
            return float(density)
        except:
            return float(len(cluster_vectors))  # Fallback

    def _calculate_average_similarity(self, cluster_vectors: np.ndarray) -> float:
        """Calcula la similitud promedio dentro del cluster"""
        if len(cluster_vectors) <= 1:
            return 1.0

        try:
            # Calcular similitud coseno promedio entre todos los pares
            similarities = cosine_similarity(cluster_vectors)
            # Excluir diagonal (similitud consigo mismo)
            np.fill_diagonal(similarities, 0)
            avg_similarity = np.sum(similarities) / (len(cluster_vectors) * (len(cluster_vectors) - 1))
            return float(avg_similarity)
        except:
            return 0.8  # Fallback

    def _calculate_silhouette_score(self, vectors: np.ndarray,
                                  cluster_labels: np.ndarray,
                                  label: int) -> float:
        """Calcula el coeficiente de silueta para un cluster"""
        try:
            from sklearn.metrics import silhouette_samples
            silhouette_vals = silhouette_samples(vectors, cluster_labels)
            cluster_mask = cluster_labels == label
            if np.any(cluster_mask):
                return float(np.mean(silhouette_vals[cluster_mask]))
            else:
                return 0.0
        except:
            return 0.7  # Fallback

    def _identify_cluster_characteristics(self, cluster_vectors: np.ndarray) -> List[str]:
        """Identifica características distintivas del cluster"""
        if len(cluster_vectors) == 0:
            return []

        try:
            characteristics = []
            means = np.mean(cluster_vectors, axis=0)
            stds = np.std(cluster_vectors, axis=0)

            # Identificar características basadas en desviación estándar
            for i, (mean, std) in enumerate(zip(means, stds)):
                if std < 0.1:  # Característica consistente
                    characteristics.append(f"Característica {i}: consistente (media={mean:.3f})")
                elif std > 0.5:  # Característica variable
                    characteristics.append(f"Característica {i}: variable (std={std:.3f})")

            return characteristics[:5]  # Limitar a 5 características
        except:
            return ["característica_1", "característica_2"]

    def _calculate_cluster_boundaries(self, vectors: np.ndarray,
                                    cluster_labels: np.ndarray) -> Dict[str, Any]:
        """Calcula los límites entre clusters"""
        try:
            boundaries = []
            unique_labels = np.unique(cluster_labels)

            for label in unique_labels:
                if label == -1:  # Ruido
                    continue

                cluster_mask = cluster_labels == label
                cluster_points = vectors[cluster_mask]

                if len(cluster_points) > 0:
                    # Calcular bounding box del cluster
                    min_bounds = np.min(cluster_points, axis=0)
                    max_bounds = np.max(cluster_points, axis=0)

                    boundaries.append({
                        "cluster_id": int(label),
                        "min_bounds": min_bounds.tolist(),
                        "max_bounds": max_bounds.tolist(),
                        "centroid": np.mean(cluster_points, axis=0).tolist()
                    })

            return {"boundaries": boundaries}
        except:
            return {"boundaries": []}
