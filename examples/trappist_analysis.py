class TRAPPISTAnalysis:
    def __init__(self, vector_db):
        self.db = vector_db
    
    def find_similar_to_trappist1e(self):
        """Encuentra planetas similares a TRAPPIST-1e en propiedades clave"""
        trappist1e_vector = self._get_trappist1e_vector()
        
        # Búsqueda en toda la base de datos
        similar_planets = self.db.find_similar_planets(
            trappist1e_vector, 
            top_k=10
        )
        
        return self._analyze_similarity_patterns(similar_planets)