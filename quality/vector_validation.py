import numpy as np
from typing import List, Dict, Any, Optional
import logging

class VectorQualityAssurance:
    """
    Sistema de validación y control de calidad para 
    vectores de exoplanetas.
    """
    
    def __init__(self):
        self.quality_thresholds = {
            'completeness': 0.7,
            'consistency': 0.8,
            'accuracy': 0.9
    }
    
    def validate_vector_integrity(self, vector: np.ndarray, 
                                   metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Valida la calidad e integridad de un vector de exoplaneta"""
        
        validation_results = {
            'completeness_score': self._calculate_completeness(vector, metadata),
            'consistency_score': self._check_consistency(vector, metadata),
            'anomaly_score': self._detect_vector_anomaly(vector),
            'is_valid': True,
            'issues': []
        }
        
        # Verificar valores faltantes
        missing_mask = np.isnan(vector)
        if missing_mask.any():
            validation_results['issues'].append({
                'type': 'missing_values',
                'features': np.where(missing_mask)[0].tolist()
            validation_results['completeness_score'] = 1 - (missing_mask.sum() / len(vector))
            validation_results['is_valid'] = validation_results['completeness_score'] > self.quality_thresholds['completeness']
        
        # Verificar consistencia física
        physical_consistency = self._validate_physical_consistency(vector, metadata)
        validation_results['consistency_score'] = physical_consistency
        
        return validation_results
    
    def _validate_physical_consistency(self, vector: np.ndarray, 
                                         metadata: Dict[str, Any]) -> float:
        """Valida la consistencia física de las características"""
        
        consistency_checks = []
        
        # Masa vs Radio (densidad razonable)
        if 'planetary_mass' in metadata and 'planetary_radius' in metadata:
            calculated_density = self._calculate_density(
                metadata['planetary_mass'],
                metadata['planetary_radius']
            ))
            
            if metadata.get('density'):
                observed_density = metadata['density']
                density_ratio = min(calculated_density, observed_density) / max(calculated_density, observed_density))
            consistency_checks.append(density_ratio)
        
        return np.mean(consistency_checks) if consistency_checks else 1.0