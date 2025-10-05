import numpy as np
from typing import Dict, Any, List
import logging

class PlanetaryFeatureEngineer:
    """
    Ingeniería avanzada de características para exoplanetas.
    Crea representaciones que encapsulan conocimientos astrofísicos.
    """
    
    def __init__(self):
        self.derived_features = self._define_derived_features()
        self.logger = logging.getLogger(__name__)
    
    def _define_derived_features(self) -> List[Dict[str, Any]]:
        """Define el conjunto de características derivadas"""
        return [
            {
                'name': 'surface_gravity',
                'formula': lambda p: p['planetary_mass'] / (p['planetary_radius'] ** 2),
                'description': "Gravedad superficial estimada",
                'dependencies': ['planetary_mass', 'planetary_radius']
            },
            {
                'name': 'habitability_index',
                'formula': self._calculate_habitability_index,
                'description': "Índice de habitabilidad basado en zona habitable conservadora"
            },
            {
                'name': 'tidal_heating_potential',
                'formula': self._calculate_tidal_heating,
                'description': "Potencial de calentamiento tidal"
            },
            {
                'name': 'star_planet_mass_ratio',
                'formula': lambda p: p['planetary_mass'] / p['stellar_mass'] if p.get('stellar_mass') else None
            },
            {
                'name': 'orbital_velocity',
                'formula': lambda p: 2 * np.pi * p['semi_major_axis'] / p['orbital_period'] if all(k in p for k in ['semi_major_axis', 'orbital_period']) else None,
                'description': "Velocidad orbital promedio"
            }
        ]
    
    def _calculate_habitability_index(self, planet_data: Dict[str, Any]) -> float:
        """Calcula un índice de habitabilidad basado en múltiples factores"""
        
        # Factores clave para habitabilidad
        factors = []
        
        # Temperatura en zona habitable
        if planet_data.get('equilibrium_temperature'):
            temp_factor = self._temperature_habitability_factor(
                planet_data['equilibrium_temperature']
            ))
            factors.append(temp_factor)
        
        # Gravedad superficial compatible con vida
        if 'surface_gravity' in planet_data:
            gravity_factor = self._gravity_habitability_factor(
                planet_data['surface_gravity']
            ))
            factors.append(gravity_factor)
        
        return np.prod(factors) if factors else 0.0
    
    def create_enhanced_feature_vector(self, raw_planet_data: Dict[str, Any]) -> np.ndarray:
        """Crea un vector de características enriquecido"""
        
        base_features = self._extract_base_features(raw_planet_data)
        derived_features = self._calculate_derived_features(raw_planet_data)
        
        # Combinar características base y derivadas
        full_vector = np.concatenate([
            base_features,
            derived_features
        ])
        
        return full_vector