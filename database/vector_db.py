class ExoplanetVectorDatabase:
    def __init__(self, dimension, metric='cosine'):
        self.dimension = dimension
        self.metric = metric
        self.vectors = []
        self.metadata = []
    
    def insert_planet(self, vector, metadata):
        """Inserta un nuevo exoplaneta en la base de datos"""
        self.vectors.append(vector)
        self.metadata.append(metadata)
    
    def find_similar_planets(self, query_vector, top_k=5):
        """Encuentra los planetas más similares al vector de consulta"""
        similarities = []
        for i, stored_vector in enumerate(self.vectors):
            similarity = self._calculate_similarity(query_vector, stored_vector)
            similarities.append((i, similarity))
        
        # Ordenar por similitud y devolver top-k
        similarities.sort(key=lambda x: x[1], reverse=True)
        return [(self.metadata[idx], sim) for idx, sim in similarities[:top_k]]