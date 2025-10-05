from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import numpy as np
from datetime import datetime

@dataclass
class QueryResult:
    """Resultado completo de una consulta"""
    results: List[SearchResult]
    query_metadata: Dict[str, Any]
    performance_metrics: Dict[str, float]
    suggested_filters: List[Dict[str, Any]]

class AdvancedQueryEngine:
    """
    Motor de consultas avanzadas que combina búsqueda vectorial
    con filtrado por metadatos para resultados precisos.
    """
    
    def __init__(self, vector_ops: VectorOperations, metadata_mgr: MetadataManager):
        self.vector_ops = vector_ops
        self.metadata_mgr = metadata_mgr
        self.logger = logging.getLogger(__name__)
    
    @monitor_agent("query_engine")
    def hybrid_similarity_search(self,
                               query_vector: np.ndarray,
                               n_results: int = 10,
                               metadata_filters: Optional[Dict] = None,
                               similarity_threshold: float = 0.7,
                               explore_similar: bool = False) -> QueryResult:
        """
        Búsqueda híbrida que combina similitud vectorial con filtros de metadatos.
        
        Args:
            query_vector: Vector de consulta para similitud
            n_results: Número máximo de resultados
            metadata_filters: Filtros opcionales por metadatos
            similarity_threshold: Umbral mínimo de similitud
            explore_similar: Si es True, explora planetas similares incluso por debajo del umbral
            
        Returns:
            Resultado de consulta con metadatos y métricas
        """
        start_time = datetime.now()
        
        try:
            # Aplicar filtros de metadatos si se proporcionan
            chroma_filters = None
            if metadata_filters:
                chroma_filters = self.metadata_mgr.create_metadata_filters(metadata_filters)
            
            # Búsqueda inicial por similitud vectorial
            initial_results = self.vector_ops.find_similar_planets(
                query_vector=query_vector,
                n_results=n_results * 2,  # Buscar más resultados para filtrar después
                filters=chroma_filters,
                include_vectors=True
            )
            
            # Aplicar umbral de similitud
            filtered_results = [
                result for result in initial_results
                if result.similarity_score >= similarity_threshold
            ]
            
            # Si no hay suficientes resultados y explore_similar está activado
            if explore_similar and len(filtered_results) < n_results // 2:
                self.logger.info("Explorando resultados similares por debajo del umbral")
                additional_results = [
                    result for result in initial_results
                    if result.similarity_score < similarity_threshold
                ][:n_results - len(filtered_results)]
                filtered_results.extend(additional_results)
            
            # Limitar al número solicitado de resultados
            final_results = filtered_results[:n_results]
            
            # Calcular métricas de rendimiento
            query_time = (datetime.now() - start_time).total_seconds()
            performance_metrics = {
                "query_time_seconds": query_time,
                "results_count": len(final_results),
                "initial_candidates": len(initial_results),
                "similarity_threshold": similarity_threshold,
                "average_similarity": (
                    np.mean([r.similarity_score for r in final_results]) 
                    if final_results else 0
                )
            }
            
            # Generar filtros sugeridos
            suggested_filters = self._generate_suggested_filters(final_results)
            
            # Metadatos de la consulta
            query_metadata = {
                "query_timestamp": start_time.isoformat(),
                "vector_dimension": len(query_vector),
                "filters_applied": bool(metadata_filters),
                "explore_mode": explore_similar
            }
            
            return QueryResult(
                results=final_results,
                query_metadata=query_metadata,
                performance_metrics=performance_metrics,
                suggested_filters=suggested_filters
            )
            
        except Exception as e:
            self.logger.error(f"Error en búsqueda híbrida: {e}")
            return QueryResult([], {}, {}, [])
    
    def _generate_suggested_filters(self, results: List[SearchResult]) -> List[Dict[str, Any]]:
        """Genera filtros sugeridos basados en los resultados"""
        if not results:
            return []
        
        # Analizar patrones en los resultados
        discovery_methods = list(set(
            r.metadata.get("discovery_method", "Unknown") for r in results
        ))
        
        star_types = list(set(
            r.metadata.get("host_star_type", "Unknown") for r in results
        ))
        
        # Calcular rangos de propiedades físicas
        masses = [r.metadata.get("planetary_mass", 0) for r in results if r.metadata.get("planetary_mass")]
        temperatures = [r.metadata.get("equilibrium_temperature", 0) for r in results if r.metadata.get("equilibrium_temperature")]
        
        suggested_filters = []
        
        if discovery_methods:
            suggested_filters.append({
                "field": "discovery_method",
                "type": "categorical",
                "values": discovery_methods[:5],  # Limitar a 5 valores
                "description": "Métodos de descubrimiento comunes en resultados similares"
            })
        
        if star_types:
            suggested_filters.append({
                "field": "host_star_type", 
                "type": "categorical",
                "values": star_types,
                "description": "Tipos estelares frecuentes en planetas similares"
            })
        
        if masses:
            suggested_filters.append({
                "field": "planetary_mass",
                "type": "range",
                "min": min(masses),
                "max": max(masses),
                "description": "Rango de masas de planetas similares"
            })
        
        return suggested_filters
    
    def find_similar_with_feedback(self,
                                 query_vector: np.ndarray,
                                 positive_feedback: List[str],
                                 negative_feedback: List[str] = None,
                                 n_results: int = 10) -> QueryResult:
        """
        Búsqueda por similitud con retroalimentación de relevancia.
        
        Args:
            query_vector: Vector de consulta inicial
            positive_feedback: IDs de planetas relevantes
            negative_feedback: IDs de planetas no relevantes
            n_results: Número de resultados deseados
            
        Returns:
            Resultados ajustados por retroalimentación
        """
        # Implementación de Relevance Feedback
        # Combina el vector de consulta original con vectores de planetas relevantes
        adjusted_vector = self._adjust_query_with_feedback(
            query_vector, positive_feedback, negative_feedback
        )
        
        # Realizar búsqueda con vector ajustado
        return self.hybrid_similarity_search(adjusted_vector, n_results)
    
    def _adjust_query_with_feedback(self,
                                  original_vector: np.ndarray,
                                  positive_ids: List[str],
                                  negative_ids: List[str]) -> np.ndarray:
        """Ajusta el vector de consulta basado en retroalimentación de relevancia"""
        # Obtener vectores de planetas con retroalimentación positiva
        positive_vectors = []
        for planet_id in positive_ids:
            planet_data = self.vector_ops.vector_db.collection.get(ids=[planet_id])
            if planet_data["embeddings"]:
                positive_vectors.append(np.array(planet_data["embeddings"][0]))
        
        if not positive_vectors:
            return original_vector
        
        # Promedio de vectores positivos (Rocchio algorithm simplificado)
        positive_mean = np.mean(positive_vectors, axis=0)
        
        # Combinar consulta original con feedback positivo
        alpha, beta = 0.7, 0.3  # Pesos para consulta original y feedback
        adjusted_vector = alpha * original_vector + beta * positive_mean
        
        # Normalizar el vector resultante
        adjusted_vector = adjusted_vector / np.linalg.norm(adjusted_vector)
        
        return adjusted_vector