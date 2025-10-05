import asyncio
from typing import List, Dict, Any, Optional
import logging
from schemas.data_models import ExoplanetVector
from processing.normalization_strategies import AdvancedPlanetaryNormalizer
from processing.feature_engineering import PlanetaryFeatureEngineer
from quality.vector_validation import VectorQualityAssurance

class VectorizationPipeline:
    """
    Pipeline completo para transformar datos brutos de exoplanetas 
    en vectores normalizados.
    """
    
    def __init__(self):
        self.normalizer = AdvancedPlanetaryNormalizer()
        self.feature_engineer = PlanetaryFeatureEngineer()
        self.quality_checker = VectorQualityAssurance()
        self.logger = logging.getLogger(__name__)
    
    async def process_batch(self, raw_planets_data: List[Dict[str, Any]] 
                         -> List[ExoplanetVector]:
        """
        Procesa un lote de datos brutos de exoplanetas.
        
        Args:
            raw_planets_data: Lista de diccionarios con datos brutos
        
        Returns:
            Lista de objetos ExoplanetVector normalizados
        """
        
        self.logger.info(f"Iniciando procesamiento de {len(raw_planets_data)} planetas")
        
        processed_vectors = []
        
        for planet_data in raw_planets_data:
            try:
                # 1. Ingeniería de características
                engineered_features = self.feature_engineer.create_enhanced_feature_vector(planet_data)
                
                # 2. Normalización avanzada
                normalized_vector = self.normalizer.normalize_planet_features(planet_data)
                
                # 3. Crear objeto vector estructurado
                planet_vector = ExoplanetVector(
                    **planet_data,
                    processing_timestamp=datetime.now()
                )
                
                # 4. Validación de calidad
                quality_report = self.quality_checker.validate_vector_integrity(
                    normalized_vector,
                    planet_data
                ))
                
                if quality_report['is_valid']:
                    processed_vectors.append(planet_vector)
                else:
                    self.logger.warning(f"Vector inválido para {planet_data.get('planet_name')}")
                
            except Exception as e:
                self.logger.error(f"Error procesando {planet_data.get('planet_name')}: {e}")
                continue
        
        self.logger.info(f"Pipeline completado: {len(processed_vectors)} vectores válidos")
        
        return processed_vectors
    
    async def run_full_pipeline(self, data_source: str) -> Dict[str, Any]:
        """Ejecuta el pipeline completo de vectorización"""
        
        pipeline_results = {
            'total_processed': 0,
            'valid_vectors': 0,
            'quality_scores': [],
            'processing_metadata': {
                'start_time': datetime.now(),
                'data_source': data_source,
                'pipeline_version': '1.0.0'
            }
        
        # Fase 1: Ingesta de datos
        raw_data = await self._ingest_from_source(data_source))
        
        # Fase 2: Procesamiento por lotes
        batch_size = 100
        for i in range(0, len(raw_data), batch_size):
            batch = raw_data[i:i + batch_size]
            processed_batch = await self.process_batch(batch)
        
        pipeline_results['total_processed'] = len(raw_data)
        pipeline_results['valid_vectors'] = len(processed_batch)
        
        return pipeline_results