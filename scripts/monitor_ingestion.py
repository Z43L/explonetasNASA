#!/usr/bin/env python3
"""
Monitor de Progreso de Ingesta de Datos

Este script monitorea el progreso de la ingesta masiva de datos
y proporciona estadísticas en tiempo real.
"""

import sys
import time
import json
from pathlib import Path
from datetime import datetime
import logging

# Agregar el directorio src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.vector_db import ExoplanetVectorDatabase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IngestionMonitor:
    """
    Monitor para el progreso de ingesta de datos
    """

    def __init__(self):
        self.vector_db = ExoplanetVectorDatabase()
        self.collections = [
            "exoplanets",
            "near_earth_objects",
            "comets",
            "planetary_systems",
            "mission_data"
        ]

    def get_ingestion_stats(self) -> dict:
        """
        Obtener estadísticas actuales de ingesta
        """
        stats = {
            "timestamp": datetime.now().isoformat(),
            "collections": {},
            "total_documents": 0,
            "total_collections": len(self.collections)
        }

        for collection_name in self.collections:
            try:
                collection = self.vector_db.client.get_collection(collection_name)
                count = collection.count()
                stats["collections"][collection_name] = {
                    "documents": count,
                    "status": "active" if count > 0 else "empty"
                }
                stats["total_documents"] += count
            except Exception as e:
                stats["collections"][collection_name] = {
                    "documents": 0,
                    "status": "error",
                    "error": str(e)
                }

        return stats

    def display_stats(self, stats: dict):
        """
        Mostrar estadísticas en formato legible
        """
        print("\n" + "="*60)
        print("📊 ESTADÍSTICAS DE INGESTA DE DATOS")
        print("="*60)
        print(f"⏰ Timestamp: {stats['timestamp']}")
        print(f"📚 Colecciones totales: {stats['total_collections']}")
        print(f"📄 Documentos totales: {stats['total_documents']}")
        print()

        for collection_name, info in stats["collections"].items():
            status_emoji = {
                "active": "✅",
                "empty": "⏳",
                "error": "❌"
            }.get(info["status"], "❓")

            print(f"{status_emoji} {collection_name}: {info['documents']} documentos")

            if "error" in info:
                print(f"   Error: {info['error']}")

        print("="*60)

    def monitor_progress(self, interval: int = 30):
        """
        Monitorear progreso en tiempo real
        """
        print("🚀 Iniciando monitoreo de progreso de ingesta...")
        print("Presiona Ctrl+C para detener")

        try:
            while True:
                stats = self.get_ingestion_stats()
                self.display_stats(stats)

                # Verificar si la ingesta está completa
                if self._is_ingestion_complete(stats):
                    print("\n🎉 ¡INGESTA COMPLETADA!")
                    break

                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n🛑 Monitoreo detenido por el usuario")

    def _is_ingestion_complete(self, stats: dict) -> bool:
        """
        Verificar si la ingesta está completa
        """
        # Considerar completa si hay al menos algunos datos en las colecciones principales
        main_collections = ["exoplanets", "near_earth_objects", "comets"]
        return all(
            stats["collections"].get(collection, {}).get("documents", 0) > 0
            for collection in main_collections
        )

def main():
    """
    Función principal
    """
    import argparse

    parser = argparse.ArgumentParser(description="Monitor de ingesta de datos")
    parser.add_argument("--interval", type=int, default=30,
                       help="Intervalo de actualización en segundos")
    parser.add_argument("--once", action="store_true",
                       help="Mostrar estadísticas una vez y salir")

    args = parser.parse_args()

    try:
        monitor = IngestionMonitor()

        if args.once:
            stats = monitor.get_ingestion_stats()
            monitor.display_stats(stats)
        else:
            monitor.monitor_progress(args.interval)

    except Exception as e:
        logger.error(f"Error en monitoreo: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Verificar que estamos en el directorio correcto
    if not Path("src").exists():
        print("❌ Error: Ejecutar desde el directorio raíz del proyecto")
        sys.exit(1)

    main()