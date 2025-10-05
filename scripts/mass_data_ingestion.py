#!/usr/bin/env python3
"""
Script de Ingesta Masiva de Datos para Base de Datos Vectorial de Exoplanetas

Este script realiza una ingesta completa de datos desde múltiples fuentes de NASA:
- NASA Exoplanet Archive (exoplanetas confirmados)
- NASA Near Earth Object Web Service (NEO/asteroides)
- NASA Small-Body Database (cometas y asteroides)

El proceso incluye:
1. Recolección de datos desde APIs
2. Procesamiento y limpieza de datos
3. Generación de embeddings vectoriales
4. Almacenamiento en ChromaDB
"""

import asyncio
import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import json

# Agregar el directorio src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agents.data_collector import CosmicArchivist
from src.agents.nasa_api_client import NASAAPIConfig, NASAEndpoint
from src.database.vector_db import ExoplanetVectorDatabase
from src.agents.data_preprocessor import UniversalTranslator
from src.config.settings import config
from src.utils.monitoring import monitor_agent

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/mass_ingestion.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class MassDataIngestion:
    """
    Orquestador de ingesta masiva de datos para poblar la base de datos vectorial
    """

    def __init__(self):
        self.nasa_config = NASAAPIConfig(
            api_key=config.nasa.api_key,
            base_url=config.nasa.base_url,
            timeout=config.nasa.timeout,
            max_retries=config.nasa.max_retries
        )

        self.archivist = CosmicArchivist(self.nasa_config)
        self.translator = UniversalTranslator()
        self.vector_db = ExoplanetVectorDatabase()

        self.stats = {
            "start_time": None,
            "end_time": None,
            "total_planets": 0,
            "total_neos": 0,
            "total_comets": 0,
            "embeddings_generated": 0,
            "errors": 0
        }

    async def collect_exoplanets_data(self) -> List[Dict[str, Any]]:
        """
        Recolectar datos completos de exoplanetas desde NASA Exoplanet Archive
        """
        logger.info("🚀 Iniciando recolección de datos de exoplanetas...")

        try:
            # Recolectar desde múltiples endpoints
            planets_data = await self.archivist.collect_comprehensive_planet_data()

            # Procesar datos adicionales
            extended_data = await self.archivist.collect_extended_planet_properties()

            # Combinar datos
            combined_data = self._merge_planet_datasets(planets_data, extended_data)

            self.stats["total_planets"] = len(combined_data)
            logger.info(f"✅ Recolectados {len(combined_data)} exoplanetas")

            return combined_data

        except Exception as e:
            logger.error(f"❌ Error recolectando exoplanetas: {e}")
            self.stats["errors"] += 1
            return []

    async def collect_neo_data(self) -> List[Dict[str, Any]]:
        """
        Recolectar datos de Objetos Cercanos a la Tierra (NEO)
        """
        logger.info("🪐 Iniciando recolección de datos NEO...")

        try:
            neo_data = await self.archivist.collect_neo_data()
            self.stats["total_neos"] = len(neo_data)
            logger.info(f"✅ Recolectados {len(neo_data)} objetos NEO")
            return neo_data

        except Exception as e:
            logger.error(f"❌ Error recolectando NEOs: {e}")
            self.stats["errors"] += 1
            return []

    async def collect_comet_data(self) -> List[Dict[str, Any]]:
        """
        Recolectar datos de cometas desde Small-Body Database
        """
        logger.info("☄️ Iniciando recolección de datos de cometas...")

        try:
            comet_data = await self.archivist.collect_comet_data()
            self.stats["total_comets"] = len(comet_data)
            logger.info(f"✅ Recolectados {len(comet_data)} cometas")
            return comet_data

        except Exception as e:
            logger.error(f"❌ Error recolectando cometas: {e}")
            self.stats["errors"] += 1
            return []

    def _merge_planet_datasets(self, planets: List[Dict], extended: List[Dict]) -> List[Dict]:
        """
        Combinar datasets de planetas con propiedades extendidas
        """
        # Crear diccionario por nombre de planeta para merge eficiente
        extended_by_name = {p.get('pl_name', ''): p for p in extended}

        merged = []
        for planet in planets:
            planet_name = planet.get('pl_name', '')
            if planet_name in extended_by_name:
                # Merge de datos
                merged_planet = {**planet, **extended_by_name[planet_name]}
                merged.append(merged_planet)
            else:
                merged.append(planet)

        return merged

    async def process_and_store_batch(self, data: List[Dict[str, Any]], collection_name: str, batch_size: int = 100):
        """
        Procesar datos en lotes y almacenarlos en la base vectorial
        """
        logger.info(f"🔄 Procesando {len(data)} registros en lotes de {batch_size}...")

        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            logger.info(f"Procesando lote {i//batch_size + 1}/{(len(data) + batch_size - 1)//batch_size}")

            try:
                # Preprocesar lote
                processed_batch = await self.translator.process_batch_async(batch)

                # Generar embeddings y almacenar
                await self.vector_db.store_batch_with_embeddings(
                    processed_batch,
                    collection_name=collection_name
                )

                self.stats["embeddings_generated"] += len(processed_batch)
                logger.info(f"✅ Procesado lote de {len(processed_batch)} registros")

                # Pequeña pausa para no sobrecargar
                await asyncio.sleep(0.1)

            except Exception as e:
                logger.error(f"❌ Error procesando lote {i//batch_size + 1}: {e}")
                self.stats["errors"] += 1

    async def run_mass_ingestion(self):
        """
        Ejecutar la ingesta masiva completa
        """
        logger.info("🌌 Iniciando Ingesta Masiva de Datos de Exoplanetas")
        logger.info("=" * 60)

        self.stats["start_time"] = datetime.now()

        try:
            # 1. Recolectar datos de exoplanetas
            planets_data = await self.collect_exoplanets_data()

            # 2. Recolectar datos NEO
            neo_data = await self.collect_neo_data()

            # 3. Recolectar datos de cometas
            comet_data = await self.collect_comet_data()

            # 4. Procesar y almacenar exoplanetas
            if planets_data:
                await self.process_and_store_batch(
                    planets_data,
                    collection_name="exoplanets",
                    batch_size=50
                )

            # 5. Procesar y almacenar NEOs
            if neo_data:
                await self.process_and_store_batch(
                    neo_data,
                    collection_name="near_earth_objects",
                    batch_size=100
                )

            # 6. Procesar y almacenar cometas
            if comet_data:
                await self.process_and_store_batch(
                    comet_data,
                    collection_name="comets",
                    batch_size=100
                )

            # 7. Generar estadísticas finales
            self.stats["end_time"] = datetime.now()
            await self._generate_final_report()

            logger.info("🎉 Ingesta Masiva Completada Exitosamente!")

        except Exception as e:
            logger.error(f"💥 Error crítico en ingesta masiva: {e}")
            self.stats["errors"] += 1
            raise

    async def _generate_final_report(self):
        """
        Generar reporte final de la ingesta
        """
        duration = self.stats["end_time"] - self.stats["start_time"]

        report = {
            "ingestion_report": {
                "timestamp": self.stats["end_time"].isoformat(),
                "duration_seconds": duration.total_seconds(),
                "total_records": self.stats["total_planets"] + self.stats["total_neos"] + self.stats["total_comets"],
                "breakdown": {
                    "exoplanets": self.stats["total_planets"],
                    "near_earth_objects": self.stats["total_neos"],
                    "comets": self.stats["total_comets"]
                },
                "embeddings_generated": self.stats["embeddings_generated"],
                "errors": self.stats["errors"]
            }
        }

        # Guardar reporte
        report_path = Path("logs/ingestion_report.json")
        report_path.parent.mkdir(exist_ok=True)

        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        logger.info(f"📊 Reporte guardado en {report_path}")
        logger.info(f"📈 Duración total: {duration}")
        logger.info(f"📊 Total de registros: {report['ingestion_report']['total_records']}")
        logger.info(f"🧠 Embeddings generados: {self.stats['embeddings_generated']}")

async def main():
    """
    Función principal para ejecutar la ingesta masiva
    """
    try:
        ingestor = MassDataIngestion()
        await ingestor.run_mass_ingestion()

    except KeyboardInterrupt:
        logger.info("🛑 Ingesta interrumpida por el usuario")
    except Exception as e:
        logger.error(f"💥 Error fatal: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Verificar que estamos en el directorio correcto
    if not Path("src").exists():
        print("❌ Error: Ejecutar desde el directorio raíz del proyecto")
        sys.exit(1)

    # Ejecutar ingesta masiva
    asyncio.run(main())