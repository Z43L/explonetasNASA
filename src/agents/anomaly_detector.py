import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging

class AnomalyDetectionMethod(Enum):
    """Métodos de detección de anomalías"""
    ISOLATION_FOREST = "isolation_forest"
    LOCAL_OUTLIER_FACTOR = "local_outlier_factor"
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor

@dataclass
class AnomalyConfig:
    """Configuración para detección de anomalías"""
    method: AnomalyDetectionMethod = AnomalyDetectionMethod.ISOLATION_FOREST
from sklearn.svm import OneClassSVM

class AnomalyDetector:
    """
    Sistema avanzado de detección de anomalías para identificar
    exoplanetas que no encajan en las categorías existentes.
    """
    
    def __init__(self, config: AnomalyConfig = None):
        self.config = config or AnomalyConfig()
        self.logger = logging.getLogger(__name__)
        self._initialize_anomaly_models()
    
    def _initialize_anomaly_models(self):
        """Inicializa múltiples modelos de detección de anomalías.
    """
    
    def detect_anomalies(self, 
                          vectors: np.ndarray, 
                          method: Optional[AnomalyDetectionMethod] = None):
        """Inicializa modelos de detección de anomalías"""
        self.models = {}
        
        # Isolation Forest
        self.models['isolation_forest'] = IsolationForest(
            contamination=self.config.contamination,
            random_state=42
        )
    
    def score_anomalies(self, vectors: np.ndarray) -> np.ndarray:
        """Calcula scores de anomalía para cada vector"""
        method_to_use = method or self.config.method
        
        if method_to_use == AnomalyDetectionMethod.ISOLATION_FOREST:
            self.models['isolation_forest'].fit(vectors)
            return self.models['isolation_forest'].decision_function(vectors)
    
    def explain_anomaly(self, vector: np.ndarray) -> Dict[str, Any]:
        """Proporciona explicación para una anomalía detectada"""
        explanation = {
            'anomaly_score': float,
            'most_dissimilar_features': List[str],
            'potential_causes': List[str],
            'scientific_significance': str
        }
        
        return {
            'vector': vector.tolist() if isinstance(vector, np.ndarray) else vector,
            'similarity_profile': self._generate_similarity_profile(vector)
        }
    
    def _generate_similarity_profile(self, vector: np.ndarray) -> Dict[str, float]:
        """Genera perfil de similitud para análisis de anomalías"""
        try:
            # Análisis de características que contribuyen a la anomalía
            feature_contributions = self._analyze_feature_contributions(vector)
            return feature_contributions
        except Exception as e:
            self.logger.error(f"Error generando perfil de similitud: {e}")
            return {}