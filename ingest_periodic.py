#!/usr/bin/env python3
"""
Sistema de Ingesta Periódica Inteligente - Exoplanet Archivist

Utiliza arquitectura agentica completa para actualizaciones i        try               try:            # Usar CosmicArchivist para recolección avanzada
            async with self.archivist.nasa_client:  # Context manager para sesión HTTP
                recent_data, metrics = await self.archivist.collect_daily_updates()
            
            logger.info(f"📊 Recolectados {len(recent_data)} objetos recientes")
            logger.info(f"📈 Métricas: {metrics.planets_collected} planetas, {metrics.api_calls_made} llamadas API")# Usar CosmicArchivist para recolección avanzada
            async with self.archivist.nasa_client:  # Context manager para sesión HTTP
                recent_data, metrics = await self.archivist.collect_daily_updates()
            
            logger.info(f"📊 Recolectados {len(recent_data)} objetos recientes")
            logger.info(f"📈 Métricas: {metrics.planets_collected} planetas, {metrics.api_calls_made} llamadas API")
            
            return recent_data

        except Exception as e:
            logger.error(f"Error recolectando datos recientes: {e}")
            return []Usar CosmicArchivist para recolección avanzada
            async with self.archivist.nasa_client:  # Context manager para sesión HTTP
                recent_data, metrics = await self.archivist.collect_daily_updates()
            
            logger.info(f"📊 Recolectados {len(recent_data)} objetos recientes")
            logger.info(f"📈 Métricas: {metrics.planets_collected} planetas, {metrics.api_calls_made} llamadas API")
            
            return recent_dataUsar CosmicArchivist para recolección avanzada
            async with self.archivist.nasa_client:  # Context manager para sesión HTTP
                recent_data, metrics = await self.archivist.collect_daily_updates()
                
            logger.info(f"📊 Recolectados {len(recent_data)} objetos recientes")
            logger.info(f"📊 Métricas: {metrics.planets_collected} planetas, {metrics.api_calls_made} llamadas API")
            
            return recent_data

        except Exception as e:
            logger.error(f"Error recolectando datos recientes: {e}")
            return []micArchivist: Recolección inteligente de nuevos datos
2. UniversalTranslator: Procesamiento y limpieza automática
3. SimilarityDetective: Detección de anomalías y patrones en nuevos datos
4. MissionDirector: Coordinación de todo el proceso
"""

import chromadb
from sentence_transformers import SentenceTransformer
import json
import os
from typing import List, Dict, Any, Optional
import numpy as np
from datetime import datetime, timedelta
import pickle
import logging
import requests
import csv
import io

# Importar arquitectura agentica
from src.agents.data_collector import CosmicArchivist
from src.agents.data_preprocessor import UniversalTranslator
from src.agents.similarity_detective import SimilarityDetective
from src.agents.nasa_api_client import NASAAPIClient, NASAAPIConfig, NASAEndpoint
from src.config.nasa_config import nasa_config
from src.database.vector_db import ExoplanetVectorDatabase

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IntelligentPeriodicIngester:
    """
    Sistema de ingesta periódica que usa agentes especializados
    """

    def __init__(self):
        logger.info("🔄 Inicializando sistema de ingesta periódica inteligente...")

        # Base de datos vectorial usando la clase especializada
        self.vector_db = ExoplanetVectorDatabase(persist_directory="./chroma_db", collection_name="exoplanets")
        self.collection = self.vector_db.collection  # Para compatibilidad con código existente

        # Modelo de embeddings
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

        # Arquitectura agentica avanzada
        self.nasa_config = NASAAPIConfig(
            base_urls={
                NASAEndpoint.EXOPLANET_ARCHIVE: nasa_config.exoplanet_archive_base_url,
                NASAEndpoint.NEO_WSS: nasa_config.neows_base_url,
                NASAEndpoint.SBDB: nasa_config.sbdb_base_url
            },
            api_key=nasa_config.api_key
        )
        
        self.archivist = CosmicArchivist(self.nasa_config)
        self.translator = UniversalTranslator()
        self.detective = SimilarityDetective(self.vector_db)

        # Estado del sistema
        self.last_update_file = "./last_update.pkl"
        self.update_stats = {
            'new_objects': 0,
            'updated_objects': 0,
            'anomalies_detected': 0,
            'patterns_discovered': 0,
            'errors': 0
        }

        logger.info("✅ Sistema de ingesta periódica inteligente inicializado con agentes avanzados")

    def get_last_update(self) -> datetime:
        """Obtener fecha de última actualización"""
        if os.path.exists(self.last_update_file):
            try:
                with open(self.last_update_file, 'rb') as f:
                    return pickle.load(f)
            except Exception as e:
                logger.warning(f"Error leyendo última actualización: {e}")
        return datetime.now() - timedelta(days=7)  # Por defecto, 7 días atrás

    def save_last_update(self):
        """Guardar fecha de última actualización"""
        try:
            with open(self.last_update_file, 'wb') as f:
                pickle.dump(datetime.now(), f)
            logger.info("💾 Fecha de última actualización guardada")
        except Exception as e:
            logger.error(f"Error guardando última actualización: {e}")

    async def intelligent_incremental_update(self) -> bool:
        """
        Actualización incremental inteligente usando toda la arquitectura agentica
        """
        logger.info("🚀 Iniciando actualización incremental inteligente...")

        try:
            start_time = datetime.now()
            last_update = self.get_last_update()

            # 1. Recolección inteligente de nuevos datos
            new_data = await self.collect_recent_data(last_update)

            if not new_data:
                logger.info("ℹ️ No hay nuevos datos para procesar")
                self.save_last_update()
                return True

            # 2. Procesamiento inteligente
            processed_data = await self.intelligent_processing(new_data)

            if not processed_data:
                logger.warning("No se pudieron procesar los nuevos datos")
                return False

            # 3. Análisis de patrones en nuevos datos
            patterns = await self.analyze_new_patterns(processed_data)

            # 4. Generación de embeddings
            embeddings = await self.create_embeddings(processed_data)

            # 5. Actualización inteligente de BD
            success = await self.smart_database_update(processed_data, embeddings, patterns)

            if success:
                self.save_last_update()

                # Reporte
                duration = datetime.now() - start_time
                logger.info(f"✅ Actualización completada en {duration.total_seconds():.1f}s")
                logger.info(f"📊 Nuevos objetos: {self.update_stats['new_objects']}")
                logger.info(f"🔄 Objetos actualizados: {self.update_stats['updated_objects']}")
                logger.info(f"🔍 Anomalías: {self.update_stats['anomalies_detected']}")

                return True

        except Exception as e:
            logger.error(f"❌ Error en actualización incremental: {e}")
            self.update_stats['errors'] += 1
            return False

    async def collect_recent_data(self, since_date: datetime) -> List[Dict[str, Any]]:
        """
        Recolección inteligente de datos recientes usando CosmicArchivist
        """
        logger.info(f"🔍 Recolectando datos desde {since_date.strftime('%Y-%m-%d')}...")

        try:
            # Usar CosmicArchivist para recolección avanzada
            
            # Ejecutar recolección asíncrona
            async with self.archivist.nasa_client:  # Context manager para sesión HTTP
                recent_data, metrics = await self.archivist.collect_daily_updates()
            
            logger.info(f"📊 Recolectados {len(recent_data)} objetos recientes")
            logger.info(f"� Métricas: {metrics.planets_collected} planetas, {metrics.api_calls_made} llamadas API")
            
            return recent_data

        except Exception as e:
            logger.error(f"Error recolectando datos recientes: {e}")
            return []

    async def intelligent_processing(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Procesamiento inteligente usando UniversalTranslator
        """
        logger.info(f"🧠 Procesando {len(raw_data)} objetos con UniversalTranslator...")

        try:
            if not raw_data:
                return []

            # Usar UniversalTranslator para preprocesamiento avanzado
            feature_vectors, processed_metadata = await self.translator.preprocess_and_vectorize(raw_data)
            
            if len(processed_metadata) == 0:
                logger.warning("No se pudieron procesar los datos con UniversalTranslator")
                return []

            # Agregar información de anomalías usando SimilarityDetective
            if len(feature_vectors) > 5:
                try:
                    # Convertir a lista para análisis de anomalías
                    vectors_list = feature_vectors.tolist() if hasattr(feature_vectors, 'tolist') else feature_vectors
                    
                    # Usar SimilarityDetective para detectar anomalías
                    anomalies_result = self.detective.detect_anomalous_planets(vectors_list)
                    
                    # Marcar anomalías en metadatos
                    if 'anomalies' in anomalies_result:
                        for i, is_anomaly in enumerate(anomalies_result['anomalies']):
                            if is_anomaly and i < len(processed_metadata):
                                processed_metadata[i]['is_anomaly'] = True
                                self.update_stats['anomalies_detected'] += 1
                                logger.info(f"🔍 Anomalía detectada: {processed_metadata[i].get('name', f'objeto_{i}')}")
                            
                except Exception as e:
                    logger.warning(f"Error en detección de anomalías: {e}")

            logger.info(f"✅ Procesados {len(processed_metadata)} objetos con UniversalTranslator")
            logger.info(f"🔍 Anomalías detectadas: {self.update_stats['anomalies_detected']}")
            
            return processed_metadata

        except Exception as e:
            logger.error(f"Error en procesamiento inteligente: {e}")
            return []

    def _clean_object_data(self, obj: Dict[str, Any]) -> Dict[str, Any]:
        """Limpieza básica de datos de objeto"""
        cleaned = obj.copy()

        # Normalizar campos numéricos
        numeric_fields = ['mass', 'radius', 'period', 'temperature', 'distance',
                         'semi_major_axis', 'eccentricity', 'inclination', 'diameter']

        for field in numeric_fields:
            if field in cleaned and cleaned[field] is not None:
                try:
                    cleaned[field] = float(cleaned[field])
                except (ValueError, TypeError):
                    cleaned[field] = None

        # Asegurar campos requeridos
        cleaned['last_updated'] = datetime.now().isoformat()

        return cleaned

    def _validate_object(self, obj: Dict[str, Any]) -> bool:
        """Validación básica de objeto"""
        if not obj.get('name'):
            return False

        obj_type = obj.get('object_type', '')

        # Validaciones específicas por tipo
        if obj_type == 'exoplanet':
            return bool(obj.get('mass') and obj.get('distance'))
        elif obj_type in ['comet', 'asteroid']:
            return bool(obj.get('name'))
        elif obj_type == 'meteorite':
            return bool(obj.get('name'))

        return True

    def _extract_features(self, obj: Dict[str, Any]) -> Optional[List[float]]:
        """Extrae features para análisis"""
        features = []

        for field in ['mass', 'radius', 'period', 'temperature', 'distance',
                     'semi_major_axis', 'eccentricity', 'inclination']:
            value = obj.get(field)
            features.append(float(value) if value is not None else 0.0)

        return features if any(f != 0 for f in features) else None

    async def analyze_new_patterns(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Análisis de patrones en nuevos datos usando SimilarityDetective
        """
        logger.info("🔍 Analizando patrones en nuevos datos con SimilarityDetective...")

        try:
            if len(data) < 3:
                return {'patterns': [], 'clusters': []}

            # Convertir datos a formato esperado por SimilarityDetective
            # Necesitamos extraer vectores de características
            feature_vectors = []
            valid_data = []
            
            for obj in data:
                features = self._extract_features(obj)
                if features is not None:
                    feature_vectors.append(features)
                    valid_data.append(obj)

            if len(feature_vectors) < 3:
                return {'patterns': [], 'clusters': []}

            # Convertir a numpy array
            vectors_array = np.array(feature_vectors)

            # Usar SimilarityDetective para clustering comprehensivo
            clustering_results = self.detective.perform_comprehensive_clustering(vectors_array)
            
            # Extraer patrones de los resultados
            patterns = []
            clusters = clustering_results.get('cluster_labels', [])
            
            if 'clusters' in clustering_results:
                for cluster_info in clustering_results['clusters']:
                    pattern = {
                        'cluster_id': cluster_info.get('id', 0),
                        'size': cluster_info.get('size', 0),
                        'new_objects': sum(1 for obj in valid_data if obj.get('is_new')),
                        'description': cluster_info.get('description', f"Patrón con {cluster_info.get('size', 0)} objetos"),
                        'centroid': cluster_info.get('centroid', [])
                    }
                    patterns.append(pattern)

            self.update_stats['patterns_discovered'] = len(patterns)
            
            logger.info(f"🔍 Descubiertos {len(patterns)} patrones en {len(valid_data)} objetos")

            return {
                'patterns': patterns,
                'clusters': clusters,
                'clustering_results': clustering_results
            }

        except Exception as e:
            logger.error(f"Error analizando patrones: {e}")
            return {'patterns': [], 'clusters': []}

    async def create_embeddings(self, data: List[Dict[str, Any]]) -> List[List[float]]:
        """Genera embeddings para nuevos datos"""
        logger.info(f"🧠 Generando embeddings para {len(data)} objetos...")

        texts = []
        for obj in data:
            text = self._create_object_description(obj)
            texts.append(text)

        embeddings = self.model.encode(texts)
        return embeddings.tolist()

    def _create_object_description(self, obj: Dict[str, Any]) -> str:
        """Crea descripción textual del objeto para embedding"""
        obj_type = obj.get('object_type', 'unknown')
        text = f"{obj.get('name', 'Objeto desconocido')} es un {obj_type}. "

        # Campos específicos por tipo
        if obj_type == 'exoplanet':
            if obj.get('star'):
                text += f"Orbita {obj['star']}. "
            for field, desc in [('mass', 'masas terrestres'), ('radius', 'radios terrestres'),
                              ('period', 'días'), ('temperature', 'K'), ('distance', 'años luz')]:
                if obj.get(field):
                    text += f"{field.capitalize()}: {obj[field]:.2f} {desc}. "

        elif obj_type in ['comet', 'asteroid']:
            for field, desc in [('diameter', 'km'), ('semi_major_axis', 'UA'),
                              ('period', 'años')]:
                if obj.get(field):
                    text += f"{field.replace('_', ' ').capitalize()}: {obj[field]:.2f} {desc}. "

        # Marcar si es nuevo o anomalía
        if obj.get('is_new'):
            text += "Objeto recientemente descubierto. "
        if obj.get('is_anomaly'):
            text += "Presenta características anómalas. "

        return text

    async def smart_database_update(self, data: List[Dict[str, Any]],
                            embeddings: List[List[float]],
                            patterns: Dict[str, Any]) -> bool:
        """
        Actualización inteligente de base de datos con deduplicación
        """
        logger.info("💾 Actualizando base de datos de forma inteligente...")

        try:
            # Obtener IDs existentes
            existing_ids = set()
            try:
                existing = self.collection.get(include=[])
                existing_ids = set(existing['ids']) if existing['ids'] else set()
            except:
                pass

            new_objects = []
            update_objects = []

            for i, obj in enumerate(data):
                obj_id = obj.get('name') or f"objeto_{i}"

                if obj_id in existing_ids:
                    update_objects.append((obj_id, obj, embeddings[i]))
                else:
                    new_objects.append((obj_id, obj, embeddings[i]))

            # Insertar nuevos objetos
            if new_objects:
                ids, metadatas, embds = zip(*new_objects)
                self.collection.add(
                    embeddings=list(embds),
                    metadatas=[self._prepare_metadata(obj) for _, obj, _ in new_objects],
                    ids=list(ids)
                )
                self.update_stats['new_objects'] += len(new_objects)
                logger.info(f"🆕 Insertados {len(new_objects)} nuevos objetos")

            # Actualizar objetos existentes
            for obj_id, obj, embedding in update_objects:
                try:
                    self.collection.update(
                        ids=[obj_id],
                        embeddings=[embedding],
                        metadatas=[self._prepare_metadata(obj)]
                    )
                    self.update_stats['updated_objects'] += 1
                except Exception as e:
                    logger.warning(f"Error actualizando {obj_id}: {e}")

            if update_objects:
                logger.info(f"🔄 Actualizados {len(update_objects)} objetos existentes")

            return True

        except Exception as e:
            logger.error(f"Error en actualización de BD: {e}")
            return False

    def _prepare_metadata(self, obj: Dict[str, Any]) -> Dict[str, Any]:
        """Prepara metadata para ChromaDB"""
        metadata = obj.copy()

        # Convertir tipos no serializables
        for key, value in metadata.items():
            if value is None:
                metadata[key] = "N/A"
            elif isinstance(value, bool):
                metadata[key] = str(value)
            elif not isinstance(value, (str, int, float)):
                metadata[key] = str(value)

        return metadata

    async def run_periodic_update(self):
        """Ejecuta actualización periódica completa"""
        logger.info("🔄 Iniciando actualización periódica inteligente...")

        success = await self.intelligent_incremental_update()

        if success:
            logger.info("✅ Actualización periódica completada exitosamente")
        else:
            logger.error("❌ Error en actualización periódica")

        return success

    def check_for_new_discoveries(self) -> List[Dict[str, Any]]:
        """Verificar nuevos descubrimientos desde la última actualización"""
        print("🔍 Verificando nuevos descubrimientos...")

        new_objects = []

        # 1. Nuevos exoplanetas
        try:
            # Para simplificar, descargamos una muestra reciente
            # En producción, usaríamos filtros de fecha
            url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name,hostname,pl_bmasse,pl_rade,pl_orbper,pl_eqt,gaia_dist,pl_habitable+from+pscomppars+where+releasedate+%3E+%272024-01-01%27&format=csv"
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            csv_data = csv.DictReader(io.StringIO(response.text))
            existing_ids = set(self.collection.get()['ids'])

            for row in csv_data:
                planet_name = row.get("pl_name", "").strip()
                if planet_name and planet_name not in existing_ids:
                    try:
                        planet = {
                            "name": planet_name,
                            "star": row.get("hostname", "").strip(),
                            "mass": float(row.get("pl_bmasse", 0) or 0),
                            "radius": float(row.get("pl_rade", 0) or 0),
                            "period": float(row.get("pl_orbper", 0) or 0),
                            "temperature": float(row.get("pl_eqt", 0) or 0),
                            "distance": float(row.get("gaia_dist", 0) or 0),
                            "habitable": row.get("pl_habitable", "0") == "1",
                            "object_type": "exoplanet",
                            "description": f"Exoplaneta {planet_name} orbitando {row.get('hostname', '')}",
                            "discovery_date": datetime.now().isoformat()
                        }

                        if (planet["mass"] > 0 and planet["radius"] > 0 and planet["distance"] > 0):
                            planet["distance"] = round(planet["distance"] * 3.08568, 1)
                            new_objects.append(planet)

                    except (ValueError, KeyError):
                        continue

        except requests.exceptions.RequestException as e:
            print(f"⚠️ Error verificando nuevos exoplanetas: {e}")

        # 2. Aquí podríamos agregar verificación de nuevos cometas/asteroides/meteoritos
        # Por simplicidad, solo actualizamos exoplanetas por ahora

        print(f"✨ Encontrados {len(new_objects)} nuevos objetos celestes.")
        return new_objects

    async def update_database(self, new_objects: List[Dict[str, Any]]):
        """Actualizar la base de datos con nuevos objetos"""
        if not new_objects:
            print("📭 No hay nuevos objetos para actualizar.")
            return

        print(f"🔄 Actualizando base de datos con {len(new_objects)} nuevos objetos...")

        # Generar embeddings
        embeddings = await self.create_embeddings(new_objects)

        # Crear relaciones (simplificado para nuevos objetos)
        relationships = self.create_basic_relationships(new_objects)

        # Preparar datos
        ids = [obj.get('name') or f"objeto_{i}" for i, obj in enumerate(new_objects)]
        metadatas = []
        for obj in new_objects:
            metadata = obj.copy()
            metadata['relationships'] = relationships.get(obj.get('name') or f"objeto_{i}", [])
            if isinstance(metadata['relationships'], list):
                metadata['relationships'] = ','.join(metadata['relationships'])
            # Convertir tipos
            for key, value in metadata.items():
                if value is None:
                    metadata[key] = "N/A"
                elif isinstance(value, bool):
                    metadata[key] = str(value)
                elif not isinstance(value, (str, int, float)):
                    metadata[key] = str(value)
            metadatas.append(metadata)

        # Insertar en lotes
        batch_size = 50
        for i in range(0, len(new_objects), batch_size):
            end_idx = min(i + batch_size, len(new_objects))
            batch_embeddings = embeddings[i:end_idx]
            batch_metadatas = metadatas[i:end_idx]
            batch_ids = ids[i:end_idx]

            self.collection.add(
                embeddings=batch_embeddings,
                metadatas=batch_metadatas,
                ids=batch_ids
            )
            print(f"  📦 Insertado lote {i//batch_size + 1} ({end_idx}/{len(new_objects)})")

        print(f"✅ Base de datos actualizada. Total objetos: {self.collection.count()}")

    def create_embeddings(self, data: List[Dict[str, Any]]) -> List[List[float]]:
        """Generar embeddings (método simplificado)"""
        texts = []
        for obj in data:
            obj_type = obj.get("object_type", "unknown")
            text = f"{obj.get('name', 'Objeto desconocido')} es un {obj_type}. {obj.get('description', '')}"
            texts.append(text)

        embeddings = self.model.encode(texts)
        return embeddings.tolist()

    def create_basic_relationships(self, data: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Crear relaciones básicas para nuevos objetos"""
        relationships = {}

        # Obtener objetos existentes para relaciones
        try:
            existing = self.collection.get(limit=1000)  # Últimos 1000 objetos
            existing_metadata = existing.get('metadatas', [])
        except:
            existing_metadata = []

        for i, obj in enumerate(data):
            name = obj.get('name', f'objeto_{i}')
            obj_type = obj.get("object_type", "unknown")
            related = []

            # Relacionar con objetos del mismo tipo existentes
            for meta in existing_metadata:
                if meta.get('object_type') == obj_type:
                    existing_name = meta.get('name')
                    if existing_name and existing_name != name:
                        related.append(existing_name)
                        if len(related) >= 3:  # Máximo 3 relaciones
                            break

            relationships[name] = related

        return relationships

if __name__ == "__main__":
    import asyncio
    ingester = IntelligentPeriodicIngester()
    asyncio.run(ingester.run_periodic_update())