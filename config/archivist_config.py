import os
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class ArchivistConfig:
    """Configuración específica para el Archivista Cósmico"""
    
    # Configuración de APIs NASA
    nasa_api_key: str
    exoplanet_archive_url: str = "https://exoplanetarchive.ipac.caltech.edu/cgi-bin/nstedAPI/nph-nstedAPI"
    neows_url: str = "https://api.nasa.gov/neo/rest/v1/feed"
    sbdb_url: str = "https://ssd-api.jpl.nasa.gov/sbdb.api"
    
    # Configuración de ejecución
    collection_interval_hours: int = 24
    max_retries: int = 3
    request_timeout: int = 30
    
    # Configuración de procesamiento
    batch_size: int = 100
    incremental_updates: bool = True
    data_quality_threshold: float = 0.5
    
    @classmethod
    def from_env(cls) -> 'ArchivistConfig':
        """Crea configuración desde variables de entorno"""
        return cls(
            nasa_api_key=os.getenv('NASA_API_KEY', 'DEMO_KEY'),
            collection_interval_hours=int(os.getenv('COLLECTION_INTERVAL_HOURS', '24')),
            max_retries=int(os.getenv('MAX_RETRIES', '3')),
            request_timeout=int(os.getenv('REQUEST_TIMEOUT', '30')),
            batch_size=int(os.getenv('BATCH_SIZE', '100')),
            incremental_updates=os.getenv('INCREMENTAL_UPDATES', 'True').lower() == 'true',
            data_quality_threshold=float(os.getenv('DATA_QUALITY_THRESHOLD', '0.5')),
            log_level=os.getenv('LOG_LEVEL', 'INFO'),
            log_file=os.getenv('LOG_FILE', 'logs/cosmic_archivist.log')
        )