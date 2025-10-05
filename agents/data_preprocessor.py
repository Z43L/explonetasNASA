
import numpy as np

from sklearn.preprocessing import MinMaxScaler





class UniversalTranslator:

    def __init__(self):

        self.scaler = MinMaxScaler()

        self.feature_columns = [

            'planetary_mass', 'planetary_radius', 'orbital_period',

            'equilibrium_temperature', 'density', 'distance_to_earth',

            'host_star_type'

        ]

    

    def preprocess_and_vectorize(self, raw_data):

        """Convierte datos brutos en vectores normalizados"""

        # Limpieza de datos

        cleaned_data = self._clean_missing_values(raw_data)

        

        # Normalización

        normalized_data = self._normalize_features(cleaned_data)

        

        # Vectorización

        vectors = self._create_feature_vectors(normalized_data)

        

        return vectors

    

    def _clean_missing_values(self, data):

        """Maneja valores faltantes en el dataset"""

        # Implementación de estrategias de imputación

        return data.fillna(method='ffill')
