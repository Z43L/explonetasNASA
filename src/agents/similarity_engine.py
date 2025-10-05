import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics.pairwise import cosine_similarity, euclidean_distances
import logging
from enum import Enum

class SimilarityMetric(Enum):
    """Métricas de similitud soportadas"""
    COSINE = "cosine"
    EUCLIDEAN = "euclidean"
    MANHATTAN = "manhattan"

class SimilarityEngine:
    """
    Motor especializado en búsquedas por similitud vectorial.
    Implementa algoritmos optimizados para alta dimensionalidad.
    """
    
    def __init__(self, metric: SimilarityMetric = SimilarityMetric.COSINE):
        self.metric = metric
        self.knn_model = None
        self.logger = logging.getLogger(__name__)
        self._initialize_models()
    
    def _initialize_models(self):
        """Inicializa modelos de machine learning para análisis de similitud"""
        self.knn_model = NearestNeighbors(
            n_neighbors=10,
            metric=self.metric.value,
            algorithm='auto'
        )
    
    def fit(self, vectors: np.ndarray):
        """
        Ajusta el modelo KNN al conjunto de vectores de entrenamiento.
        
        Args:
            vectors: Array de vectores de características
        """
        try:
            self.knn_model.fit(vectors)
            self.logger.info(f"Modelo KNN ajustado con {len(vectors)} vectores")
            
        except Exception as e:
            self.logger.error(f"Error ajustando modelo KNN: {e}")
            raise
    
    def find_similar_vectors(self,
                            query_vector: np.ndarray,
                            k: int = 5,
                            return_distance: bool = True) -> Tuple[List[int], Optional[np.ndarray]]:
        """
        Encuentra los k vectores más similares.

        Args:
            query_vector: Vector de consulta
            k: Número de vecinos a encontrar
        """
        try:
            if len(query_vector.shape) == 1:
                query_vector = query_vector.reshape(1, -1)

            distances, indices = self.knn_model.kneighbors(
                query_vector,
                n_neighbors=k,
                return_distance=return_distance
            )

            return indices[0], distances[0] if return_distance else indices[0]

        except Exception as e:
            self.logger.error(f"Error en búsqueda KNN: {e}")
            return [], None
    
    def calculate_similarity_matrix(self, vectors: np.ndarray) -> np.ndarray:
        """
        Calcula la matriz completa de similitudes.

        Args:
            vectors: Array de vectores a comparar
        """
        # Método directo para matrices pequeñas
        if len(vectors) <= 1000:
            if self.metric == SimilarityMetric.COSINE:
                return cosine_similarity(vectors)
            elif self.metric == SimilarityMetric.EUCLIDEAN:
                # Usar distancia euclidiana
                distances = euclidean_distances(vectors)
                return 1 - distances  # Convertir a similitud
        else:
            # Para conjuntos grandes, calcular por partes
            return self._calculate_large_similarity_matrix(vectors)
    
    def _calculate_large_similarity_matrix(self, vectors: np.ndarray) -> np.ndarray:
        """Calcula matriz de similitud para conjuntos grandes"""
        batch_size = 1000
        similarity_matrix = np.zeros((len(vectors), len(vectors)))

        for i in range(0, len(vectors), batch_size):
            batch = vectors[i:i + batch_size]
            batch_similarities = cosine_similarity(batch, vectors)
            similarity_matrix[i:i + batch_size] = batch_similarities

        return similarity_matrix