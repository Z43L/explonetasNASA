import numpy as np
from sklearn.manifold import TSNE, UMAP
from sklearn.decomposition import PCA
from typing import Tuple, Optional
import logging

class DimensionalityReducer:
    """
    Sistema de reducción de dimensionalidad para visualización 
    y análisis de espacios de características.
    """
    
    def __init__(self):
        self.reducers = {
            'tsne': TSNE(n_components=2, random_state=42, perplexity=30),
            'umap': UMAP(n_components=2, random_state=42, n_neighbors=15),
            'pca': PCA(n_components=2)
        }
        self.logger = logging.getLogger(__name__)
    
    def reduce_for_visualization(self, vectors: np.ndarray, 
                                      method: str = 'umap') -> Tuple[np.ndarray, Any]:
        """
        Reduce la dimensionalidad de los vectores para visualización.
        
        Args:
            vectors: Array de vectores de alta dimensionalidad
            method: Método de reducción ('tsne', 'umap', 'pca')
        
        Returns:
            Tupla con vectores reducidos y el modelo ajustado
        """
        
        if method not in self.reducers:
            raise ValueError(f"Método {method} no soportado")
        
        reducer = self.reducers[method]
        reduced_vectors = reducer.fit_transform(vectors)
        
        self.logger.info(
            f"Reducción dimensional completada: "
            f"{vectors.shape[1]}D → {reducer.n_components}D"
        )
        
        return reduced_vectors, reducer
    
    def create_multiscale_embeddings(self, vectors: np.ndarray) -> Dict[str, np.ndarray]:
        """Crea embeddings en múltiples escalas para diferentes propósitos"""
        
        results = {}
        
        # Reducción para visualización 2D
        results['2d'] = self.reduce_for_visualization(vectors, 'umap')
        
        # Reducción para análisis 3D
        reducer_3d = UMAP(n_components=3, random_state=42)
        results['3d'] = reducer_3d.fit_transform(vectors)
        
        return results