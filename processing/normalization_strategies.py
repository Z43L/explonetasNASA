import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from typing import Dict, Any, Optional
import logging

class AdvancedPlanetaryNormalizer:
    """
    Sistema avanzado de normalización adaptado específicamente 
    para datos de exoplanetas.
    """
    
    def __init__(self):
        self.scalers: Dict[str, Any] = {}
        self.feature_stats: Dict[str, Dict] = {}
        self.logger = logging.getLogger(__name__)
    
    def fit_normalization_parameters(self, raw_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Calcula parámetros de normalización óptimos para 
    características astronómicas.
    """
        
        for feature in raw_data.columns:
            if raw_data[feature].dtype in [np.float64, np.int64]:
                self._fit_feature_scaler(feature, raw_data[feature])
        
        return self._get_normalization_summary()
    
    def _fit_feature_scaler(self, feature_name: str, feature_data: pd.Series):
        """Ajusta el escalador óptimo para cada característica"""
        
        # Analizar distribución de datos
        skewness = feature_data.skew()
        has_outliers = self._detect_outliers(feature_data)
        
        # Seleccionar estrategia basada en propiedades estadísticas
        if abs(skewness) > 1.0:
            # Distribución altamente sesgada, usar transformación logarítmica
            self.scalers[feature_name] = {
                'type': 'log_minmax',
                'min': feature_data.min(),
                'max': feature_data.max(),
                'skewness': skewness,
                'strategy': 'logarithmic_normalization'
            }
        elif has_outliers:
            # Presencia de outliers, usar RobustScaler
            self.scalers[feature_name] = RobustScaler()
            self.scalers[feature_name].fit(feature_data.values.reshape(-1, 1))
        else:
            # Distribución aproximadamente normal
            self.scalers[feature_name] = MinMaxScaler()
            self.scalers[feature_name].fit(feature_data.values.reshape(-1, 1))
    
    def normalize_planet_features(self, planet_data: Dict[str, Any]) -> np.ndarray:
        """Aplica normalización avanzada a los datos de un exoplaneta"""
        
        normalized_features = []
        
        for feature_spec in self.feature_schema.features:
            raw_value = planet_data.get(feature_spec.name)
            
            if raw_value is None:
                # Imputar valor faltante
                normalized_value = self._impute_missing_value(feature_spec, planet_data)
                
                normalized_features.append(normalized_value)
        
        return np.array(normalized_features)
    
    def _detect_outliers(self, data: pd.Series, threshold: float = 3.0) -> bool:
        """Detecta si una característica tiene valores atípicos"""
        if len(data) < 10:
            return False
        
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR
        
        return ((data < lower_bound) | (data > upper_bound)).any()