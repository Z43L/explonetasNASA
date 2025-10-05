import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.impute import KNNImputer
from sklearn.ensemble import IsolationForest
from typing import List, Dict, Any, Tuple, Optional
import logging
from dataclasses import dataclass
from datetime import datetime
from src.config.settings import config
from src.utils.monitoring import monitor_agent

@dataclass
class PreprocessingConfig:
    """Configuración avanzada del pipeline de preprocesamiento"""
    
    # Estrategias de normalización
    normalization_method: str = "robust"  # "minmax", "standard", "robust"
    imputation_strategy: str = "knn"      # "knn", "iterative", "simple"
    
    # Umbrales de calidad
    min_data_completeness: float = 0.6    # Mínimo de datos completos requeridos
    outlier_contamination: float = 0.05   # Proporción esperada de outliers
    
    # Características a incluir
    numeric_features: List[str] = None
    categorical_features: List[str] = None
    derived_features: List[str] = None
    
    def __post_init__(self):
        if self.numeric_features is None:
            self.numeric_features = [
                'mass', 'radius', 'orbital_period', 'equilibrium_temperature',
                'density', 'host_star_temperature', 'host_star_mass', 
                'host_star_radius', 'distance_to_earth'
            ]
        
        if self.categorical_features is None:
            self.categorical_features = ['host_star_type', 'discovery_method']
        
        if self.derived_features is None:
            self.derived_features = [
                'surface_gravity', 'habitability_index', 'star_planet_mass_ratio',
                'orbital_velocity', 'transit_depth_estimate'
            ]

class FeatureEngineeringPipeline:
    """
    Pipeline avanzado de ingeniería de características para exoplanetas.
    Crea características derivadas basadas en principios astrofísicos.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    async def compute_derived_features(self, planet_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Calcula características derivadas avanzadas para un planeta.
        Maneja valores None de forma segura.
        """
        try:
            derived = {}
            
            # Extraer valores con manejo seguro de None
            mass = self._safe_float(planet_data.get('mass'))
            radius = self._safe_float(planet_data.get('radius'))
            orbital_period = self._safe_float(planet_data.get('orbital_period'))
            star_mass = self._safe_float(planet_data.get('host_star_mass'))
            star_radius = self._safe_float(planet_data.get('host_star_radius'))
            
            # Gravedad superficial (si tenemos masa y radio)
            if mass is not None and radius is not None:
                # G * M / R^2 (unidades simplificadas)
                derived['surface_gravity'] = (mass * 6.67430e-11) / (radius * 6.371e6) ** 2
            else:
                derived['surface_gravity'] = None
            
            # Índice de habitabilidad simplificado
            equilibrium_temp = self._safe_float(planet_data.get('equilibrium_temperature'))
            if equilibrium_temp is not None:
                # Escala de 0-1 basada en temperatura habitable
                temp_score = max(0, 1 - abs(equilibrium_temp - 255) / 100)
                derived['habitability_index'] = temp_score
            else:
                derived['habitability_index'] = None
            
            # Relación masa estrella-planeta
            if mass is not None and star_mass is not None:
                derived['star_planet_mass_ratio'] = star_mass / mass
            else:
                derived['star_planet_mass_ratio'] = None
            
            # Velocidad orbital (simplificada)
            if orbital_period is not None and star_mass is not None:
                # Usando tercera ley de Kepler simplificada
                derived['orbital_velocity'] = (2 * 3.14159 / orbital_period) * (star_mass ** (1/3))
            else:
                derived['orbital_velocity'] = None
            
            # Estimación de profundidad de tránsito
            if radius is not None and star_radius is not None:
                derived['transit_depth_estimate'] = (radius / star_radius) ** 2
            else:
                derived['transit_depth_estimate'] = None
            
            return derived
            
        except Exception as e:
            self.logger.warning(f"Error calculando características derivadas: {e}")
            return {}
    
    def _safe_float(self, value: Any) -> Optional[float]:
        """Convierte valor a float de forma segura, retornando None si falla"""
        if value is None:
            return None
        try:
            return float(value)
        except (ValueError, TypeError):
            return None

class UniversalTranslator:
    """
    Agente especializado en transformar datos brutos en vectores normalizados.
    Implementa un pipeline completo de preprocesamiento con validación de calidad.
    """
    
    def __init__(self, preprocessing_config: PreprocessingConfig = None):
        self.config = preprocessing_config or PreprocessingConfig()
        self.feature_engineer = FeatureEngineeringPipeline()
        
        # Inicializar componentes de preprocesamiento
        self.scalers = {}
        self.imputer = None
        self.outlier_detector = None
        self.feature_names = []
        
        self.logger = logging.getLogger(__name__)
        self._initialize_components()
    
    def _initialize_components(self):
        """Inicializa los componentes del pipeline de preprocesamiento"""
        # Inicializar scalers para cada tipo de característica
        for feature in self.config.numeric_features:
            if self.config.normalization_method == "minmax":
                self.scalers[feature] = MinMaxScaler()
            elif self.config.normalization_method == "standard":
                self.scalers[feature] = StandardScaler()
            else:  # robust
                self.scalers[feature] = RobustScaler()
        
        # Configurar imputación
        if self.config.imputation_strategy == "knn":
            self.imputer = KNNImputer(n_neighbors=5)
        
        # Inicializar detector de outliers
        self.outlier_detector = IsolationForest(
            contamination=self.config.outlier_contamination,
            random_state=42
        )
    
    @monitor_agent("universal_translator")
    async def preprocess_and_vectorize(self, raw_planets_data: List[Dict[str, Any]]) -> Tuple[np.ndarray, List[Dict]]:
        """
        Transforma datos brutos de planetas en vectores normalizados.
        
        Args:
            raw_planets_data: Lista de diccionarios con datos brutos de planetas
            
        Returns:
            Tupla con (vectores normalizados, metadatos enriquecidos)
        """
        self.logger.info(f"Iniciando preprocesamiento de {len(raw_planets_data)} planetas")
        
        # Convertir a DataFrame para procesamiento
        df = pd.DataFrame(raw_planets_data)
        
        # Aplicar pipeline completo
        processed_df = await self._apply_preprocessing_pipeline(df)
        
        if processed_df.empty:
            self.logger.warning("No hay datos válidos después del preprocesamiento")
            return np.array([]), []
        
        # Extraer vectores y metadatos
        feature_vectors = self._extract_feature_vectors(processed_df)
        enriched_metadata = self._create_enriched_metadata(processed_df)
        
        self.logger.info(
            f"Preprocesamiento completado: {feature_vectors.shape[0]} vectores creados "
            f"con {feature_vectors.shape[1]} características"
        )
        
        return feature_vectors, enriched_metadata
    
    async def _apply_preprocessing_pipeline(self, df: pd.DataFrame) -> pd.DataFrame:
        """Aplica el pipeline completo de preprocesamiento"""
        
        # 1. Limpieza inicial y filtrado
        df_clean = await self._clean_and_filter_data(df)
        if df_clean.empty:
            return df_clean
        
        # 2. Ingeniería de características
        df_engineered = await self._apply_feature_engineering(df_clean)
        
        # 3. Codificación de variables categóricas
        df_encoded = await self._encode_categorical_features(df_engineered)
        
        # 4. Imputación de valores faltantes
        df_imputed = await self._impute_missing_values(df_encoded)
        
        # 5. Normalización
        df_normalized = await self._normalize_features(df_imputed)
        
        # 6. Detección de outliers
        df_final = await self._detect_and_handle_outliers(df_normalized)
        
        return df_final
    
    async def _clean_and_filter_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpia y filtra datos basándose en criterios de calidad"""
        df_clean = df.copy()
        
        # Filtrar planetas con datos insuficientes
        required_columns = ['mass', 'radius', 'orbital_period']
        completeness_mask = df_clean[required_columns].notna().all(axis=1)
        df_clean = df_clean[completeness_mask]
        
        # Filtrar valores físicamente imposibles
        physical_constraints_mask = (
            (df_clean['mass'] > 0) & 
            (df_clean['radius'] > 0) & 
            (df_clean['orbital_period'] > 0)
        )
        df_clean = df_clean[physical_constraints_mask]
        
        self.logger.info(
            f"Después de limpieza: {len(df_clean)}/{len(df)} planetas retenidos"
        )
        
        return df_clean
    
    async def _apply_feature_engineering(self, df: pd.DataFrame) -> pd.DataFrame:
        """Aplica ingeniería de características avanzada"""
        df_engineered = df.copy()
        
        # Calcular características derivadas para cada planeta
        derived_features = []
        for _, planet in df_engineered.iterrows():
            planet_dict = planet.to_dict()
            derived = await self.feature_engineer.compute_derived_features(planet_dict)
            derived_features.append(derived)
        
        # Combinar características derivadas
        derived_df = pd.DataFrame(derived_features)
        df_engineered = pd.concat([df_engineered, derived_df], axis=1)
        
        return df_engineered
    
    async def _encode_categorical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Codifica variables categóricas usando one-hot encoding"""
        df_encoded = df.copy()
        
        for cat_feature in self.config.categorical_features:
            if cat_feature in df_encoded.columns:
                # One-hot encoding simple
                dummies = pd.get_dummies(df_encoded[cat_feature], prefix=cat_feature)
                df_encoded = pd.concat([df_encoded, dummies], axis=1)
                df_encoded = df_encoded.drop(cat_feature, axis=1)
        
        return df_encoded
    
    async def _impute_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Imputa valores faltantes usando la estrategia configurada"""
        df_imputed = df.copy()
        
        if self.imputer is not None:
            # Solo imputar columnas numéricas
            numeric_cols = df_imputed.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                df_imputed[numeric_cols] = self.imputer.fit_transform(df_imputed[numeric_cols])
        
        return df_imputed
    
    async def _normalize_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normaliza las características numéricas"""
        df_normalized = df.copy()
        
        for feature in self.config.numeric_features:
            if feature in df_normalized.columns and feature in self.scalers:
                # Asegurar que no hay NaN antes de escalar
                feature_data = df_normalized[feature].fillna(df_normalized[feature].median())
                df_normalized[feature] = self.scalers[feature].fit_transform(
                    feature_data.values.reshape(-1, 1)
                ).flatten()
        
        return df_normalized
    
    async def _detect_and_handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Detecta y maneja outliers usando Isolation Forest"""
        df_clean = df.copy()
        
        # Solo aplicar a características numéricas
        numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0 and self.outlier_detector is not None:
            # Predecir outliers
            outlier_predictions = self.outlier_detector.fit_predict(df_clean[numeric_cols])
            
            # Filtrar outliers (mantener solo inliers: prediction == 1)
            inlier_mask = outlier_predictions == 1
            df_clean = df_clean[inlier_mask]
            
            self.logger.info(
                f"Después de filtrado de outliers: {len(df_clean)}/{len(df)} planetas retenidos"
            )
        
        return df_clean
    
    def _extract_feature_vectors(self, df: pd.DataFrame) -> np.ndarray:
        """Extrae vectores de características del DataFrame procesado"""
        # Seleccionar solo columnas numéricas para el vector
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        self.feature_names = list(numeric_cols)
        
        # Convertir a numpy array, manejando NaN
        feature_matrix = df[numeric_cols].fillna(0).values
        
        return feature_matrix
    
    def _create_enriched_metadata(self, df: pd.DataFrame) -> List[Dict]:
        """Crea metadatos enriquecidos para cada planeta"""
        enriched_metadata = []
        
        for _, row in df.iterrows():
            metadata = {
                'planet_name': row.get('name', 'Unknown'),
                'processing_timestamp': datetime.now().isoformat(),
                'data_quality_score': self._calculate_data_quality(row),
                'derived_features_count': len(self.config.derived_features),
                'original_features': {k: v for k, v in row.items() if pd.notna(v)}
            }
            enriched_metadata.append(metadata)
        
        return enriched_metadata
    
    def _calculate_data_quality(self, row: pd.Series) -> float:
        """Calcula un score de calidad de datos para una fila"""
        total_features = len(row)
        non_null_features = row.notna().sum()
        
        return non_null_features / total_features if total_features > 0 else 0.0
