import numpy as np
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum

class DistanceMetric(Enum):
    """M    def _process_search_results(self, results: Dict, 
                             distance_metric: DistanceMetric) -> List[SearchResult]:ricas de distancia soportadas"""
    COSINE = "cosine"
    EUCLIDEAN = "l2"
    MANHATTAN = "l1"
    DOT_PRODUCT = "ip"

@dataclass
class SearchResult:
    """Resultado de búsqueda por similitud"""
    planet_id: str
    planet_name: str
    similarity_score: float
    distance: float
    metadata: Dict[str, Any]
    vector: Optional[np.ndarray] = None

class VectorOperations:
    """
    Operaciones avanzadas sobre la base de datos vectorial.
    Incluye inserción, búsqueda y gestión de datos.
    """
    
    def __init__(self, vector_db: 'ExoplanetVectorDatabase'):
        self.vector_db = vector_db
        self.logger = logging.getLogger(__name__)
    
    @monitor_agent("vector_operations")
    def insert_planets_batch(self, vectors: np.ndarray, 
                           metadatas: List[Dict], 
                           ids: List[str]) -> Dict[str, Any]:
        """
        Inserta un lote de exoplanetas en la base de datos vectorial.
        
        Args:
            vectors: Array de vectores de características
            metadatas: Lista de metadatos para cada planeta
            ids: Lista de identificadores únicos
            
        Returns:
            Diccionario con estadísticas de la operación
        """
        try:
            if len(vectors) != len(metadatas) or len(vectors) != len(ids):
                raise ValueError("Los arrays de entrada deben tener la misma longitud")
            
            # Convertir numpy arrays a listas para ChromaDB
            vectors_list = vectors.tolist() if isinstance(vectors, np.ndarray) else vectors
            
            # Preparar metadatos con timestamp
            enriched_metadatas = []
            for metadata in metadatas:
                enriched_metadata = metadata.copy()
                enriched_metadata.update({
                    "ingestion_timestamp": datetime.now().isoformat(),
                    "vector_dimension": len(vectors_list[0]) if vectors_list else 0
                })
                enriched_metadatas.append(enriched_metadata)
            
            # Inserción en lote
            self.vector_db.collection.add(
                embeddings=vectors_list,
                metadatas=enriched_metadatas,
                ids=ids
            )
            
            stats = {
                "inserted_count": len(ids),
                "vector_dimension": len(vectors_list[0]) if vectors_list else 0,
                "timestamp": datetime.now().isoformat(),
                "collection_size": self.vector_db.collection.count()
            }
            
            self.logger.info(
                f"Inserción exitosa: {len(ids)} planetas añadidos. "
                f"Tamaño total de la colección: {stats['collection_size']}"
            )
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Error en inserción por lotes: {e}")
            raise
    
    @monitor_agent("vector_operations")
    def find_similar_planets(self, 
                           query_vector: np.ndarray, 
                           n_results: int = 10,
                           filters: Optional[Dict] = None,
                           include_vectors: bool = False,
                           distance_metric: DistanceMetric = DistanceMetric.COSINE) -> List[SearchResult]:
        """
        Encuentra los planetas más similares al vector de consulta.
        
        Args:
            query_vector: Vector de consulta para búsqueda de similitud
            n_results: Número de resultados a retornar
            filters: Filtros opcionales por metadatos
            include_vectors: Incluir vectores en los resultados
            distance_metric: Métrica de distancia a utilizar
            
        Returns:
            Lista de planetas similares ordenados por similitud
        """
        try:
            # Configurar parámetros de búsqueda
            search_params = {
                "query_embeddings": [query_vector.tolist()],
                "n_results": n_results,
                "include": ["metadatas", "distances"]
            }
            
            if include_vectors:
                search_params["include"].append("embeddings")
            
            if filters:
                search_params["where"] = self._build_filter_condition(filters)
            
            # Ejecutar búsqueda
            results = self.vector_db.collection.query(**search_params)
            
            # Procesar resultados
            similar_planets = self._process_search_results(results, distance_metric)
            
            self.logger.info(
                f"Búsqueda completada: {len(similar_planets)} resultados encontrados"
            )
            
            return similar_planets
            
        except Exception as e:
            self.logger.error(f"Error en búsqueda por similitud: {e}")
            return []
    
    def _build_filter_condition(self, filters: Dict) -> Dict:
        """
        Construye condiciones de filtro para consultas con metadatos.
        
        Args:
            filters: Diccionario con condiciones de filtro
            
        Returns:
            Condiciones de filtro en formato ChromaDB
        """
        conditions = {}
        
        for key, value in filters.items():
            if isinstance(value, (int, float)):
                conditions[key] = value
            elif isinstance(value, str):
                conditions[key] = {"$eq": value}
            elif isinstance(value, list):
                conditions[key] = {"$in": value}
            elif isinstance(value, dict) and "range" in value:
                # Soporte para rangos: {"range": [min, max]}
                conditions[key] = {"$gte": value["range"][0], "$lte": value["range"][1]}
        
        return conditions
    
    def _process_search_results(self, results: Dict, 
                             distance_metric: DistanceMetric) -> List[SearchResult]:
        """Procesa y enriquece los resultados de búsqueda"""
        similar_planets = []
        
        if not results["ids"] or not results["ids"][0]:
            return similar_planets
        
        for i, (planet_id, metadata, distance) in enumerate(zip(
            results["ids"][0], 
            results["metadatas"][0], 
            results["distances"][0]
        )):
            # Convertir distancia a score de similitud
            similarity_score = self._distance_to_similarity(distance, distance_metric)
            
            # Crear objeto de resultado
            planet_result = SearchResult(
                planet_id=planet_id,
                planet_name=metadata.get("name", "Unknown"),
                similarity_score=similarity_score,
                distance=distance,
                metadata=metadata
            )
            
            # Incluir vector si fue solicitado
            if "embeddings" in results and results["embeddings"][0]:
                planet_result.vector = np.array(results["embeddings"][0][i])
            
            similar_planets.append(planet_result)
        
        # Ordenar por similitud (mayor a menor)
        similar_planets.sort(key=lambda x: x.similarity_score, reverse=True)
        
        return similar_planets
    
    def _distance_to_similarity(self, distance: float, metric: DistanceMetric) -> float:
        """Convierte distancia a score de similitud normalizado"""
        if metric == DistanceMetric.COSINE:
            # Para similitud coseno, distance = 1 - similarity
            return max(0.0, 1.0 - distance)
        elif metric == DistanceMetric.EUCLIDEAN:
            # Normalizar distancia euclidiana a [0, 1]
            return 1.0 / (1.0 + distance)
        else:
            return 1.0 / (1.0 + distance)