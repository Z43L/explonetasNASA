from dataclasses import dataclass
from typing import Dict, List, Any
from enum import Enum

class VectorDBTechnology(Enum):
    CHROMADB = "chromadb"
    PINECONE = "pinecone"
    WEAVIATE = "weaviate"
    QDRANT = "qdrant"

@dataclass
class TechnologyEvaluation:
    """Evaluación comparativa de tecnologías de bases de datos vectoriales"""
    
    criteria_weights = {
        "performance": 0.25,
        "scalability": 0.20,
        "ease_of_use": 0.15,
        "cost": 0.15,
        "community": 0.10,
        "features": 0.15
    }
    
    def evaluate_chromadb(self) -> Dict[str, float]:
        """Evaluación detallada de ChromaDB para nuestro caso de uso"""
        return {
            "performance": 0.9,    # Excelente rendimiento en búsquedas ANN
            "scalability": 0.8,    # Buena escalabilidad horizontal
            "ease_of_use": 0.95,   # API Python nativa muy intuitiva
            "cost": 1.0,           # Open-source, sin costos de licencia
            "community": 0.7,      # Comunidad creciente
            "features": 0.85,      # Funcionalidades esenciales presentes
            "total_score": 0.87    # Puntuación ponderada
        }
    
    def get_technology_recommendation(self) -> str:
        """Recomendación final basada en evaluación técnica"""
        scores = {
            VectorDBTechnology.CHROMADB: self.evaluate_chromadb()["total_score"],
            VectorDBTechnology.PINECONE: 0.78,
            VectorDBTechnology.WEAVIATE: 0.82,
            VectorDBTechnology.QDRANT: 0.79
        }
        
        recommended_tech = max(scores, key=scores.get)
        return f"Tecnología recomendada: {recommended_tech.value} (Score: {scores[recommended_tech]:.2f})"

# Evaluación y justificación
evaluator = TechnologyEvaluation()
print(evaluator.get_technology_recommendation())