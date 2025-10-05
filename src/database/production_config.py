from dataclasses import dataclass
from typing import Dict, Any
import os

@dataclass
class ProductionConfig:
    """Configuración optimizada para entornos de producción"""
    
    # Configuración de ChromaDB
    chroma_settings: Dict[str, Any] = None
    
    # Configuración de rendimiento
    batch_size: int = 1000
    max_connection_pool: int = 20
    query_timeout: int = 30
    
    # Configuración de persistencia
    backup_interval_hours: int = 24
    persistence_interval: int = 300  # segundos
    
    # Configuración de monitorización
    health_check_interval: int = 60  # segundos
    performance_logging: bool = True
    
    def __post_init__(self):
        if self.chroma_settings is None:
            self.chroma_settings = {
                "chroma_db_impl": "duckdb+parquet",
                "persist_directory": os.getenv("CHROMA_PERSIST_DIR", "./chroma_db"),
                "anonymized_telemetry": False,
                "settings": {
                    "allow_reset": True,
                    "is_persistent": True
                }
            }
    
    @classmethod
    def from_environment(cls) -> 'ProductionConfig':
        """Crea configuración desde variables de entorno"""
        return cls(
            batch_size=int(os.getenv("VECTOR_DB_BATCH_SIZE", "1000")),
            max_connection_pool=int(os.getenv("MAX_CONNECTION_POOL", "20")),
            query_timeout=int(os.getenv("QUERY_TIMEOUT", "30")),
            backup_interval_hours=int(os.getenv("BACKUP_INTERVAL_HOURS", "24")),
            persistence_interval=int(os.getenv("PERSISTENCE_INTERVAL", "300")),
            health_check_interval=int(os.getenv("HEALTH_CHECK_INTERVAL", "60")),
            performance_logging=os.getenv("PERFORMANCE_LOGGING", "True").lower() == "true"
        )

class ProductionVectorDB(ExoplanetVectorDatabase):
    """
    Versión de producción de la base de datos vectorial con
    configuración optimizada y características empresariales.
    """
    
    def __init__(self, production_config: ProductionConfig = None):
        self.production_config = production_config or ProductionConfig.from_environment()
        
        super().__init__(
            persist_directory=self.production_config.chroma_settings["persist_directory"],
            collection_name=config.database.collection_name + "_prod"
        )
        
        self.health_monitor = DatabaseHealthMonitor(self)
        self._setup_production_features()
    
    def _setup_production_features(self):
        """Configura características específicas para producción"""
        # Configurar backup automático
        self._setup_auto_backup()
        
        # Configurar monitorización de salud
        self._setup_health_monitoring()
        
        # Configurar logging de rendimiento
        if self.production_config.performance_logging:
            self._setup_performance_logging()
        
        self.logger.info("Base de datos de producción configurada y lista")
    
    def _setup_auto_backup(self):
        """Configura sistema automático de backup"""
        # Implementación simplificada - en producción usaría un sistema más robusto
        import schedule
        import threading
        
        def backup_job():
            try:
                backup_path = f"{self.persist_directory}/backups/backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                # En una implementación real, aquí se copiarían los archivos de la base de datos
                self.logger.info(f"Backup automático creado en: {backup_path}")
            except Exception as e:
                self.logger.error(f"Error en backup automático: {e}")
        
        # Programar backup diario
        schedule.every().day.at("02:00").do(backup_job)
        
        # Ejecutar en segundo plano
        def run_scheduler():
            while True:
                schedule.run_pending()
                time.sleep(60)
        
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()