#!/usr/bin/env python3
"""
Script de inicialización de la base de datos vectorial
"""

import asyncio
import logging
from src.database.vector_db import ExoplanetVectorDatabase
from src.config.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def initialize_vector_database():
    """Inicializa la base de datos vectorial con configuraciones óptimas"""
    
    logger.info("🚀 Inicializando base de datos vectorial...")
    
    try:
        # Crear instancia de la base de datos
        vector_db = ExoplanetVectorDatabase()
        
        # Verificar conexión
        if vector_db.client.heartbeat():
            logger.info("✅ Conexión a ChromaDB establecida")
        else:
            logger.error("❌ No se pudo conectar a ChromaDB")
            return False
        
        # Crear colección si no existe
        collections = [col.name for col in vector_db.client.list_collections()]
        
        if settings.database.collection_name not in collections:
            vector_db.collection = vector_db.client.create_collection(
                name=settings.database.collection_name,
                metadata=settings.database.collection_metadata
            )
            logger.info(f"✅ Colección '{settings.database.collection_name}' creada")
        else:
            vector_db.collection = vector_db.client.get_collection(
                settings.database.collection_name
            )
            logger.info(f"✅ Colección '{settings.database.collection_name}' cargada")
        
        # Verificar configuración de la colección
        collection_info = vector_db.collection.get()
        logger.info(f"📊 Colección configurada con {len(collection_info['ids'])} elementos")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error inicializando base de datos: {e}")
        return False

async def main():
    """Función principal"""
    success = await initialize_vector_database()
    
    if success:
        logger.info("🎉 Base de datos vectorial inicializada exitosamente")
    else:
        logger.error("💥 Error en la inicialización de la base de datos")
        exit(1)

if __name__ == "__main__":
    asyncio.run(main())