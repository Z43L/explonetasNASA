#!/usr/bin/env python3
"""
Script de Inicialización de Base de Datos para el Sistema de Exoplanetas

Este script prepara la base de datos vectorial antes de la ingesta masiva:
1. Verifica conectividad con ChromaDB
2. Crea las colecciones necesarias
3. Configura índices y optimizaciones
4. Verifica espacio disponible
"""

import sys
import logging
from pathlib import Path
from datetime import datetime
import json

# Agregar el directorio src al path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.vector_db import ExoplanetVectorDatabase
from src.config.settings import config

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/db_init.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class DatabaseInitializer:
    """
    Inicializador de base de datos para el sistema de exoplanetas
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

    def initialize_database(self):
        """
        Inicializar la base de datos con todas las colecciones necesarias
        """
        logger.info("🗄️ Iniciando inicialización de base de datos...")

        try:
            # Verificar conectividad
            self._check_connectivity()

            # Crear colecciones
            self._create_collections()

            # Configurar metadatos
            self._setup_metadata()

            # Verificar configuración
            self._verify_setup()

            logger.info("✅ Inicialización de base de datos completada exitosamente")

        except Exception as e:
            logger.error(f"❌ Error en inicialización de base de datos: {e}")
            raise

    def _check_connectivity(self):
        """
        Verificar conectividad con la base de datos
        """
        logger.info("🔍 Verificando conectividad con ChromaDB...")

        try:
            # Intentar crear una colección de prueba
            test_collection = self.vector_db.client.create_collection("test_connection")
            self.vector_db.client.delete_collection("test_connection")
            logger.info("✅ Conectividad con ChromaDB verificada")

        except Exception as e:
            logger.error(f"❌ Error de conectividad con ChromaDB: {e}")
            raise

    def _create_collections(self):
        """
        Crear todas las colecciones necesarias
        """
        logger.info("📚 Creando colecciones...")

        for collection_name in self.collections:
            try:
                # Verificar si la colección ya existe
                try:
                    collection = self.vector_db.client.get_collection(collection_name)
                    logger.info(f"ℹ️ Colección '{collection_name}' ya existe")
                except:
                    # Crear colección si no existe
                    collection = self.vector_db.client.create_collection(
                        name=collection_name,
                        metadata={
                            "created_at": datetime.now().isoformat(),
                            "description": f"Colección para datos de {collection_name.replace('_', ' ')}",
                            "data_type": collection_name,
                            "version": "1.0"
                        }
                    )
                    logger.info(f"✅ Colección '{collection_name}' creada")

            except Exception as e:
                logger.error(f"❌ Error creando colección '{collection_name}': {e}")
                raise

    def _setup_metadata(self):
        """
        Configurar metadatos globales de la base de datos
        """
        logger.info("🏷️ Configurando metadatos...")

        metadata = {
            "database_info": {
                "name": "Exoplanet Vector Database",
                "version": "1.0.0",
                "created_at": datetime.now().isoformat(),
                "collections": self.collections,
                "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
                "description": "Base de datos vectorial especializada en datos de exoplanetas y objetos celestes"
            },
            "data_sources": [
                "NASA Exoplanet Archive",
                "NASA Near Earth Object Web Service",
                "NASA Small-Body Database",
                "ESA Planetary Systems"
            ],
            "last_updated": datetime.now().isoformat()
        }

        # Guardar metadatos en un archivo
        metadata_path = Path("data/database_metadata.json")
        metadata_path.parent.mkdir(exist_ok=True)

        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2, default=str)

        logger.info(f"✅ Metadatos guardados en {metadata_path}")

    def _verify_setup(self):
        """
        Verificar que la configuración sea correcta
        """
        logger.info("🔍 Verificando configuración...")

        # Verificar que todas las colecciones existan
        for collection_name in self.collections:
            try:
                collection = self.vector_db.client.get_collection(collection_name)
                count = collection.count()
                logger.info(f"✅ Colección '{collection_name}': {count} documentos")
            except Exception as e:
                logger.error(f"❌ Error verificando colección '{collection_name}': {e}")
                raise

        # Verificar espacio disponible (si es posible)
        try:
            persist_dir = Path(self.vector_db.persist_directory)
            if persist_dir.exists():
                import shutil
                total, used, free = shutil.disk_usage(persist_dir)
                free_gb = free / (1024**3)
                logger.info(f"💾 Espacio disponible: {free_gb:.2f} GB")
        except:
            logger.info("ℹ️ No se pudo verificar espacio en disco")

    def get_database_stats(self) -> dict:
        """
        Obtener estadísticas de la base de datos
        """
        stats = {
            "collections": {},
            "total_documents": 0,
            "timestamp": datetime.now().isoformat()
        }

        for collection_name in self.collections:
            try:
                collection = self.vector_db.client.get_collection(collection_name)
                count = collection.count()
                stats["collections"][collection_name] = count
                stats["total_documents"] += count
            except:
                stats["collections"][collection_name] = 0

        return stats

def main():
    """
    Función principal
    """
    try:
        initializer = DatabaseInitializer()
        initializer.initialize_database()

        # Mostrar estadísticas finales
        stats = initializer.get_database_stats()
        logger.info("📊 Estadísticas de base de datos:")
        for collection, count in stats["collections"].items():
            logger.info(f"  {collection}: {count} documentos")
        logger.info(f"  Total: {stats['total_documents']} documentos")

    except Exception as e:
        logger.error(f"💥 Error fatal en inicialización: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Verificar que estamos en el directorio correcto
    if not Path("src").exists():
        print("❌ Error: Ejecutar desde el directorio raíz del proyecto")
        sys.exit(1)

    main()