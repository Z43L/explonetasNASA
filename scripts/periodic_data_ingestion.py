#!/usr/bin/env python3
"""
Script de Ingesta Periódica de Datos para Base de Datos Vectorial de Exoplanetas

Este script programa la ingesta de datos de manera periódica en segundo plano,
iniciando cada 60 minutos y ajustando el intervalo gradualmente para optimizar
el rendimiento sin afectar la aplicación principal.
"""

import asyncio
import logging
import sys
from pathlib import Path
from datetime import datetime
import time

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

# Agregar el directorio src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mass_data_ingestion import MassDataIngestion

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/periodic_ingestion.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class PeriodicDataIngestion:
    """
    Orquestador de ingesta periódica de datos
    """

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.ingestor = MassDataIngestion()
        self.run_count = 0
        self.current_interval = 60  # minutos iniciales

    async def run_ingestion_job(self):
        """
        Ejecutar una sesión de ingesta de datos
        """
        self.run_count += 1
        logger.info(f"🚀 Iniciando ingesta periódica #{self.run_count} (intervalo: {self.current_interval} min)")

        try:
            start_time = datetime.now()
            await self.ingestor.run_mass_ingestion()
            duration = datetime.now() - start_time

            logger.info(f"✅ Ingesta #{self.run_count} completada en {duration}")

            # Ajustar intervalo gradualmente (de menos en menos)
            # Después de 5 ejecuciones, reducir intervalo en 10 minutos, mínimo 10 min
            if self.run_count % 5 == 0 and self.current_interval > 10:
                self.current_interval = max(10, self.current_interval - 10)
                logger.info(f"⏰ Ajustando intervalo a {self.current_interval} minutos")

                # Reprogramar el job con nuevo intervalo
                self.scheduler.reschedule_job(
                    'data_ingestion',
                    trigger=IntervalTrigger(minutes=self.current_interval)
                )

        except Exception as e:
            logger.error(f"❌ Error en ingesta #{self.run_count}: {e}")

    async def start_scheduler(self):
        """
        Iniciar el programador de tareas
        """
        logger.info("📅 Iniciando programador de ingesta periódica...")

        # Programar ejecuciones periódicas cada 60 minutos (sin ejecución inicial)
        self.scheduler.add_job(
            self.run_ingestion_job,
            trigger=IntervalTrigger(minutes=self.current_interval),
            id='data_ingestion',
            name='Periodic Data Ingestion'
        )

        # Iniciar el scheduler
        self.scheduler.start()
        logger.info(f"✅ Programador iniciado. Primera ejecución en {self.current_interval} minutos.")

        try:
            # Mantener el programa corriendo
            while True:
                await asyncio.sleep(60)  # Verificar cada minuto
        except (KeyboardInterrupt, SystemExit):
            logger.info("🛑 Deteniendo programador...")
            self.scheduler.shutdown()
            logger.info("✅ Programador detenido.")

async def main():
    """
    Función principal
    """
    try:
        periodic_ingestor = PeriodicDataIngestion()
        await periodic_ingestor.start_scheduler()

    except KeyboardInterrupt:
        logger.info("🛑 Ingesta periódica interrumpida por el usuario")
    except Exception as e:
        logger.error(f"💥 Error fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Verificar que estamos en el directorio correcto
    if not Path("src").exists():
        print("❌ Error: Ejecutar desde el directorio raíz del proyecto")
        sys.exit(1)

    # Ejecutar ingesta periódica
    asyncio.run(main())