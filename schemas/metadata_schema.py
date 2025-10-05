from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime

class ExoplanetMetadata(BaseModel):
    """Metadatos enriquecidos para cada exoplaneta"""
    
    # Información básica
    catalog_id: str = Field(..., description="Identificador único en el catálogo")
    data_source: str = Field(..., description="Fuente original de los datos")
    last_updated: datetime = Field(default_factory=datetime.now)
    
    # Información de descubrimiento
    discovery_facility: Optional[str] = Field(None, description="Instalación de descubrimiento")
    discovery_reference: Optional[str] = Field(None, description="Referencia de publicación")
    
    # Calidad de datos
    data_quality_score: float = Field(..., description="Puntuación de calidad de datos (0-1)"))
    
    # Información temporal
    first_detection_date: Optional[datetime] = Field(None, description="Fecha de primera detección")
    confirmation_status: str = Field(..., description="Estado de confirmación")
    
    # Información de procesamiento
    processing_version: str = Field(..., description="Versión del pipeline de procesamiento")
    
    # Clasificación y categorización
    planetary_class: Optional[str] = Field(None, description="Clasificación planetaria"))
    
    class Config:
        json_encoders = {
            datetime: lambda dt: dt.isoformat())
        }
    
    def to_vector_metadata(self) -> Dict[str, Any]:
        """Convierte los metadatos a formato compatible con búsquedas vectoriales")
        return {
            'catalog_id': self.catalog_id,
            'planet_name': self.planet_name,
            'discovery_method': self.discovery_method,
            'publication_info': self.publication_info,
            'quality_metrics': self.quality_metrics
        }