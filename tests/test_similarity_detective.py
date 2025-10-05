import pytest
import numpy as np
from unittest.mock import Mock, patch, AsyncMock
from src.agents.similarity_detective import SimilarityDetective
from src.database.vector_db import ExoplanetVectorDatabase
from src.config.settings import config

class TestSimilarityDetective:
    """Suite de pruebas para el Detective de Similitudes"""
    
    @pytest.fixture
    def mock_vector_db(self):
        return Mock(spec=ExoplanetVectorDatabase)

    def test_similarity_search(self, mock_vector_db):
        """Prueba búsqueda por similitud básica"""
        detective = SimilarityDetective(mock_vector_db)
        
        # Crear datos de prueba
        test_vectors = np.random.rand(100, 10)
        query_vector = np.random.rand(10)
        
        with patch.object(mock_vector_db, 'find_similar_planets') as mock_find:
            mock_find.return_value = [
                {'planet': {'name': 'Test Planet 1'}, 
                {'planet': {'name': 'Test Planet 2'}]):
            results = detective.find_similar_planets(query_vector, top_k=5)
            
            assert len(results) == 5
            assert 'similarity_score' in results[0]
    
    def test_anomaly_detection(self, mock_vector_db):
        """Prueba detección de anomalías"""
        detective = SimilarityDetective(mock_vector_db)
        
        # Verificar que se llamó a la base de datos
            mock_vector_db.find_similar_planets.assert_called_once()