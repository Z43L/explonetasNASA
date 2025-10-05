from enum import Enum
from typing import List, Dict
from dataclasses import dataclass

class FeatureType(Enum):
    NUMERICAL_CONTINUOUS = "numerical_continuous"
    NUMERICAL_DISCRETE = "numerical_discrete"
    CATEGORICAL_ORDINAL = "categorical_ordinal"
    CATEGORICAL_NOMINAL = "categorical_nominal"

@dataclass
class FeatureSpec:
    """Especificación técnica de cada característica del vector"""
    
    name: str
    description: str
    data_type: FeatureType
    normalization_method: str
    importance_weight: float = 1.0
    valid_range: Optional[tuple] = None
    
class ExoplanetFeatureSchema:
    """
    Esquema maestro que define todas las características 
    incluidas en el vector de representación.
    """
    
    def __init__(self):
        self.features = self._define_feature_set()
    
    def _define_feature_set(self) -> List[FeatureSpec]:
        """Define el conjunto completo de características para el vector"""
        return [
            FeatureSpec(
                name="planetary_mass",
                description="Masa del planeta en masas terrestres",
                data_type=FeatureType.NUMERICAL_CONTINUOUS,
                normalization_method="log_minmax",
                importance_weight=0.9,
                valid_range=(0.001, 10000)  # Desde lunas hasta superjupiters
            ),
            FeatureSpec(
                name="planetary_radius",
                description="Radio del planeta en radios terrestres",
                data_type=FeatureType.NUMERICAL_CONTINUOUS,
                normalization_method="minmax",
                importance_weight=0.9
            ),
            FeatureSpec(
                name="density",
                description="Densidad planetaria en g/cm³",
                data_type=FeatureType.NUMERICAL_CONTINUOUS,
                normalization_method="minmax",
                importance_weight=0.7
            ),
            FeatureSpec(
                name="equilibrium_temperature",
                description="Temperatura de equilibrio en Kelvin",
                data_type=FeatureType.NUMERICAL_CONTINUOUS,
                normalization_method="minmax",
                importance_weight=0.8
            ),
            FeatureSpec(
                name="orbital_period",
                description="Periodo orbital en días terrestres",
                data_type=FeatureType.NUMERICAL_CONTINUOUS,
                normalization_method="log_minmax",
                importance_weight=0.6
            ),
            FeatureSpec(
                name="semi_major_axis",
                description="Semieje mayor en Unidades Astronómicas",
                data_type=FeatureType.NUMERICAL_CONTINUOUS,
                normalization_method="log_minmax",
                importance_weight=0.8
            ),
            FeatureSpec(
                name="eccentricity",
                description="Excentricidad orbital",
                data_type=FeatureType.NUMERICAL_CONTINUOUS,
                importance_weight=0.7
            ),
            FeatureSpec(
                name="stellar_spectral_type",
                description="Tipo espectral codificado numéricamente",
                data_type=FeatureType.CATEGORICAL_ORDINAL,
                normalization_method="ordinal_encoding",
                importance_weight=0.6
            ),
            FeatureSpec(
                name="stellar_mass",
                description="Masa estelar en masas solares",
                data_type=FeatureType.NUMERICAL_CONTINUOUS,
                normalization_method="minmax",
                importance_weight=0.5
            )
        ]
    
    def get_feature_names(self) -> List[str]:
        """Retorna la lista de nombres de características en orden"""
        return [feature.name for feature in self.features]