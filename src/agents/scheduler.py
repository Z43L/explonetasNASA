import schedule
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Callable, Optional
from dataclasses import dataclass
from enum import Enum

class ScheduleFrequency(Enum):
    """Frecuencias de ejecución programadas"""
    DAILY = "daily"
    HOURLY = "hourly"
    WEEKLY = "weekly"
    CUSTOM = "custom"

@dataclass
class ScheduledTask:
    """Configuración de tarea programada"""
    name: str
    function: Callable
    frequency: ScheduleFrequency
    start_time: Optional[str] = None  # HH:MM para tareas diarias
    enabled: bool = True

class CosmicArchivistScheduler:
    """
    Sistema de programación para ejecución automatizada del Archivista Cósmico.
    Maneja ejecución periódica, manejo de errores y registro de ejecuciones.
    """
    
    def __init__(self, archivist: 'CosmicArchivist'):
        self.archivist = archivist
        self.logger = logging.getLogger(__name__)
        self.scheduled_tasks: List[ScheduledTask] = []
        self.is_running = False
        
    def setup_daily_schedule(self, execution_time: str = "02:00"):
        """
        Configura la ejecución diaria automática.
        
        Args:
            execution_time: Hora de ejecución en formato HH:MM (UTC)
        """
        daily_task = ScheduledTask(
            name="daily_data_collection",
            function=self._execute_daily_collection,
            frequency=ScheduleFrequency.DAILY,
            start_time=execution_time
        )
        
        self.scheduled_tasks.append(daily_task)
        self.logger.info(f"Programada recolección diaria a las {execution_time} UTC")
    
    async def start_scheduler(self):
        """Inicia el programador en segundo plano"""
        self.is_running = True
        self.logger.info("🚀 Iniciando programador del Archivista Cósmico")
        
        # Programar todas las tareas configuradas
        for task in self.scheduled_tasks:
            if task.enabled:
                self._schedule_task(task)
        
        # Ejecutar el loop del programador
        while self.is_running:
            schedule.run_pending()
            await asyncio.sleep(60)  # Revisar cada minuto
    
    def stop_scheduler(self):
        """Detiene el programador"""
        self.is_running = False
        schedule.clear()
        self.logger.info("🛑 Programador detenido")
    
    def _schedule_task(self, task: ScheduledTask):
        """Programa una tarea individual según su frecuencia"""
        if task.frequency == ScheduleFrequency.DAILY and task.start_time:
            schedule.every().day.at(task.start_time).do(
                self._run_scheduled_task, task
            ).tag(task.name)
        
        elif task.frequency == ScheduleFrequency.HOURLY:
            schedule.every().hour.do(
                self._run_scheduled_task, task
            ).tag(task.name)
        
        elif task.frequency == ScheduleFrequency.WEEKLY:
            schedule.every().week.do(
                self._run_scheduled_task, task
            ).tag(task.name)
    
    def _run_scheduled_task(self, task: ScheduledTask):
        """Ejecuta una tarea programada con manejo de errores"""
        try:
            # Ejecutar en el event loop existente
            if asyncio.iscoroutinefunction(task.function):
                asyncio.create_task(task.function())
            else:
                task.function()
                
            self.logger.info(f"✅ Tarea {task.name} completada exitosamente")
            
        except Exception as e:
            self.logger.error(f"❌ Error en tarea programada {task.name}: {e}")
    
    async def _execute_daily_collection(self):
        """Ejecuta la recolección diaria de datos"""
        
        try:
            collected_data, metrics = await self.archivist.collect_daily_updates()

            # Registrar métricas de la ejecución
            self.logger.info(
                f"📊 Métricas recolección: "
                f"{metrics.planets_collected} planetas, "
                f"{metrics.api_calls_made} llamadas API, "
                f"{metrics.collection_duration:.2f}s duración"
            )

        except Exception as e:
            self.logger.error(f"Error en recolección diaria: {e}")
    
    def _log_collection_metrics(self, metrics: DataCollectionMetrics):
        """Registra métricas de la recolección para monitoreo"""
        self.logger.info(
            f"📊 Métricas recolección: "
            f"{metrics.planets_collected} planetas, "
            f"{metrics.api_calls_made} llamadas API, "
            f"{metrics.collection_duration:.2f}s duración"
        )

# Configuración específica para el Archivista Cósmico
def create_nasa_api_config() -> NASAAPIConfig:
    """Crea la configuración para las APIs de la NASA"""
    return NASAAPIConfig(
        base_urls={
            NASAEndpoint.EXOPLANET_ARCHIVE: 
                "https://exoplanetarchive.ipac.caltech.edu/cgi-bin/nstedAPI/nph-nstedAPI",
            NASAEndpoint.NEO_WSS: 
                "https://api.nasa.gov/neo/rest/v1/feed",
            NASAEndpoint.SBDB: 
                "https://ssd-api.jpl.nasa.gov/sbdb.api"
        },
        api_key=config.nasa.api_key,
        rate_limit_per_hour=1000,
        max_retries=3,
        timeout_seconds=30
    )

# Factory para crear instancia configurada
class CosmicArchivistFactory:
    """Factory para crear instancias configuradas del Archivista Cósmico"""
    
    @staticmethod
    def create_archivist() -> CosmicArchivist:
        """Crea una instancia completamente configurada del Archivista Cósmico"""
        nasa_config = create_nasa_api_config()
        return CosmicArchivist(nasa_config)
    
    @staticmethod
    def create_archivist_with_scheduler() -> Tuple[CosmicArchivist, CosmicArchivistScheduler]:
        """Crea el Archivista Cósmico con su programador"""
        archivist = CosmicArchivistFactory.create_archivist()
        scheduler = CosmicArchivistScheduler(archivist)
        scheduler.setup_daily_schedule()

        return archivist, scheduler