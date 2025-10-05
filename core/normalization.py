import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler

class PlanetaryNormalizer:
    def __init__(self):
        self.scalers = {
            'minmax': MinMaxScaler(feature_range=(0, 1)),
            'standard': StandardScaler()
        }
    
    def normalize_features(self, raw_features, method='minmax'):
        """
        Normaliza características planetarias para comparación consistente
        
        Args:
            raw_features: Array de características brutas
            method: Método de normalización ('minmax' o 'standard')
        """
        scaler = self.scalers[method]
        normalized = scaler.fit_transform(raw_features)
        return normalized
    
    def create_comparable_vector(self, planet_data):
        """Crea un vector normalizado para comparación de exoplanetas"""
        # Selección y ordenamiento de características clave
        selected_features = self._select_relevant_features(planet_data)
        
        # Normalización robusta
        normalized_vector = self.normalize_features(selected_features)
        
        return normalized_vector.flatten()