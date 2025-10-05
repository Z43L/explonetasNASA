#!/usr/bin/env python3
"""
Script principal para ejecutar el Archivista Cósmico.
Puede ejecutarse como script independiente o como servicio.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Agregar el directorio src al path
sys.path.append(str(Path(__file__).parent.parent))

from src.agents.data_collector import CosmicArchivistFactory
from src.utils.monitoring import monitoring_system

async def main():
    """Función principal de ejecución del Archivista Cósmico"""
    
    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/cosmic_archivist.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("🌟 Iniciando Archivista Cósmico...")
        
        # Crear instancia del archivista con programador
        archivist, scheduler = CosmicArchivistFactory.create_archivist_with_scheduler()
        
        # Ejecutar recolección inicial inmediata
        logger.info("Ejecutando recolección inicial...")
        initial_data, metrics = await archivist.collect_daily_updates()
        
        logger.info(f"Recolección inicial completada: {len(initial_data)} planetas procesados")
        
        # Iniciar programador para ejecuciones automáticas
        logger.info("Iniciando programador para ejecuciones automáticas...")
        await scheduler.start_scheduler()
        
    except KeyboardInterrupt:
        logger.info("Received interrupt signal. Shutting down...")
        scheduler.stop_scheduler()
    except Exception as e:
        logger.error(f"Error fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())