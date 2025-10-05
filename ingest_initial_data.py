#!/usr/bin/env python3
"""
Sistema de Ingesta Inteligente Agentica - Exoplanet Archivist

Este sistema utiliza arquitectura agentica completa para:
1. Recolectar datos en tiempo real de múltiples APIs de NASA
2. Procesar y limpiar datos automáticamente
3. Detectar patrones y anomalías
4. Actualizar base de datos vectorial de forma inteligente
"""

import chromadb
from sentence_transformers import SentenceTransformer
import json
import os
from typing import List, Dict, Any, Optional
import numpy as np
import logging
from datetime import datetime
import pandas as pd

# Importar arquitectura agentica
from agents.data_collector import CosmicArchivist
from agents.data_preprocessor import UniversalTranslator
from agents.similarity_analyzer import SimilarityDetective
from agents.mission_director import MissionDirector
from nasa_api_client import NASAAPIClient

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IntelligentIngestionSystem:
    """
    Sistema de ingesta inteligente que coordina múltiples agentes especializados
    """

    def __init__(self):
        logger.info("🤖 Inicializando sistema de ingesta inteligente...")

        # Base de datos vectorial
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.client.get_or_create_collection(name="exoplanets")

        # Modelo de embeddings
        self.model = SentenceTransformer('all-MiniLM-L6-v2')

        # Arquitectura agentica
        self.nasa_client = NASAAPIClient()
        self.archivist = CosmicArchivist()
        self.translator = UniversalTranslator()
        self.detective = SimilarityDetective(self.collection)

        # Estado del sistema
        self.last_ingestion = None
        self.ingestion_stats = {
            'total_objects': 0,
            'new_objects': 0,
            'updated_objects': 0,
            'anomalies_detected': 0,
            'patterns_discovered': 0
        }

        logger.info("✅ Sistema inicializado correctamente")

    def intelligent_data_collection(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Recolección inteligente de datos usando CosmicArchivist
        """
        logger.info("🔍 Iniciando recolección inteligente de datos...")

        try:
            # Usar el cliente NASA directamente para mayor control
            all_data = self.nasa_client.get_all_celestial_objects()

            # Procesar y validar datos con el archivist
            processed_data = self.archivist.collect_daily_data()

            if processed_data:
                # Fusionar datos del cliente directo con los del archivist
                all_data['processed_recent'] = processed_data

            # Log de estadísticas
            for data_type, objects in all_data.items():
                logger.info(f"📊 {data_type}: {len(objects)} objetos recolectados")

            return all_data

        except Exception as e:
            logger.error(f"❌ Error en recolección de datos: {e}")
            return {}

    def intelligent_preprocessing(self, raw_data: Dict[str, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        """
        Preprocesamiento inteligente usando UniversalTranslator
        """
        logger.info("🧠 Iniciando preprocesamiento inteligente...")

        try:
            # Aplanar datos de diferentes fuentes
            flattened_data = []
            for source, objects in raw_data.items():
                for obj in objects:
                    obj['data_source_type'] = source
                    flattened_data.append(obj)

            logger.info(f"📊 Preprocesando {len(flattened_data)} objetos...")

            # Usar UniversalTranslator para limpieza y normalización
            if flattened_data:
                # Convertir a DataFrame para mejor procesamiento
                df = pd.DataFrame(flattened_data)

                # Limpieza básica
                df = self._clean_dataframe(df)

                # Detección de anomalías
                anomalies = self.detective.find_anomalies(df.values.tolist()) if len(df) > 10 else []

                # Marcar anomalías
                if anomalies:
                    anomaly_indices = [i for i, is_anomaly in enumerate(anomalies) if is_anomaly]
                    for idx in anomaly_indices:
                        if idx < len(flattened_data):
                            flattened_data[idx]['is_anomaly'] = True
                            self.ingestion_stats['anomalies_detected'] += 1

                logger.info(f"🔍 Detectadas {self.ingestion_stats['anomalies_detected']} anomalías")

            # Filtrar objetos válidos
            valid_objects = [obj for obj in flattened_data if self._is_valid_object(obj)]

            logger.info(f"✅ Preprocesamiento completado: {len(valid_objects)} objetos válidos")
            return valid_objects

        except Exception as e:
            logger.error(f"❌ Error en preprocesamiento: {e}")
            return []

    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpieza inteligente del DataFrame"""
        # Remover duplicados
        df = df.drop_duplicates(subset=['name'], keep='first')

        # Convertir tipos de datos
        numeric_columns = ['mass', 'radius', 'period', 'temperature', 'distance',
                          'semi_major_axis', 'eccentricity', 'inclination', 'diameter']

        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # Llenar valores faltantes con medianas por tipo de objeto
        for obj_type in df['object_type'].unique():
            type_mask = df['object_type'] == obj_type
            for col in numeric_columns:
                if col in df.columns:
                    median_val = df.loc[type_mask, col].median()
                    if pd.notna(median_val):
                        df.loc[type_mask & df[col].isna(), col] = median_val

        return df

    def _is_valid_object(self, obj: Dict[str, Any]) -> bool:
        """Validación inteligente de objetos"""
        # Reglas básicas de validación
        if not obj.get('name'):
            return False

        obj_type = obj.get('object_type', '')

        if obj_type == 'exoplanet':
            # Exoplanetas necesitan masa, radio y distancia
            required_fields = ['mass', 'radius', 'distance']
            return all(obj.get(field) and obj[field] > 0 for field in required_fields)

        elif obj_type in ['comet', 'asteroid']:
            # Cuerpos menores necesitan al menos nombre y algún dato orbital
            return bool(obj.get('semi_major_axis') or obj.get('diameter'))

        elif obj_type == 'meteorite':
            # Meteoritos necesitan al menos nombre
            return True

        return False

    def pattern_discovery(self, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Descubrimiento de patrones usando SimilarityDetective
        """
        logger.info("🔍 Iniciando descubrimiento de patrones...")

        try:
            # Preparar datos para clustering
            feature_data = []
            valid_objects = []

            for obj in data:
                features = self._extract_features(obj)
                if features:
                    feature_data.append(features)
                    valid_objects.append(obj)

            if len(feature_data) < 5:
                logger.warning("Insuficientes datos para análisis de patrones")
                return {'clusters': [], 'patterns': []}

            # Detectar clusters
            clusters = self.detective.detect_planet_clusters(feature_data)

            # Analizar patrones por cluster
            patterns = self._analyze_cluster_patterns(valid_objects, clusters)

            logger.info(f"🎯 Descubiertos {len(patterns)} patrones en {len(set(clusters))} clusters")

            self.ingestion_stats['patterns_discovered'] = len(patterns)

            return {
                'clusters': clusters.tolist(),
                'patterns': patterns,
                'feature_data': feature_data
            }

        except Exception as e:
            logger.error(f"❌ Error en descubrimiento de patrones: {e}")
            return {'clusters': [], 'patterns': []}

    def _extract_features(self, obj: Dict[str, Any]) -> Optional[List[float]]:
        """Extrae features numéricos para análisis"""
        features = []

        # Features universales
        for field in ['mass', 'radius', 'period', 'temperature', 'distance',
                     'semi_major_axis', 'eccentricity', 'inclination', 'diameter']:
            value = obj.get(field)
            if value is not None and isinstance(value, (int, float)):
                features.append(float(value))
            else:
                features.append(0.0)

        # Normalizar features
        if features and any(f != 0 for f in features):
            return features
        return None

    def _analyze_cluster_patterns(self, objects: List[Dict[str, Any]], clusters: np.ndarray) -> List[Dict[str, Any]]:
        """Analiza patrones en los clusters descubiertos"""
        patterns = []
        unique_clusters = set(clusters)

        for cluster_id in unique_clusters:
            if cluster_id == -1:  # Outliers en DBSCAN
                continue

            cluster_objects = [obj for i, obj in enumerate(objects) if clusters[i] == cluster_id]

            if len(cluster_objects) < 3:  # Clusters muy pequeños
                continue

            # Analizar características del cluster
            pattern = {
                'cluster_id': int(cluster_id),
                'size': len(cluster_objects),
                'object_types': list(set(obj.get('object_type', 'unknown') for obj in cluster_objects)),
                'avg_mass': np.mean([obj.get('mass', 0) for obj in cluster_objects if obj.get('mass')]),
                'avg_temperature': np.mean([obj.get('temperature', 0) for obj in cluster_objects if obj.get('temperature')]),
                'avg_distance': np.mean([obj.get('distance', 0) for obj in cluster_objects if obj.get('distance')]),
                'description': self._describe_cluster(cluster_objects)
            }

            patterns.append(pattern)

        return patterns

    def _describe_cluster(self, objects: List[Dict[str, Any]]) -> str:
        """Genera descripción automática del cluster"""
        obj_types = list(set(obj.get('object_type', 'unknown') for obj in objects))

        if len(obj_types) == 1:
            obj_type = obj_types[0]
            if obj_type == 'exoplanet':
                habitable = sum(1 for obj in objects if obj.get('habitable'))
                return f"Grupo de {len(objects)} exoplanetas ({habitable} habitables)"
            elif obj_type == 'asteroid':
                return f"Grupo de {len(objects)} asteroides"
            elif obj_type == 'comet':
                return f"Grupo de {len(objects)} cometas"
            else:
                return f"Grupo de {len(objects)} objetos tipo {obj_type}"
        else:
            return f"Grupo mixto de {len(objects)} objetos: {', '.join(obj_types)}"

    def create_embeddings(self, data: List[Dict[str, Any]]) -> List[List[float]]:
        """Genera embeddings enriquecidos con patrones descubiertos"""
        logger.info(f"🧠 Generando embeddings para {len(data)} objetos...")

        texts = []
        for obj in data:
            # Crear texto descriptivo enriquecido
            obj_type = obj.get("object_type", "unknown")

            text = f"{obj['name']} es un {obj_type}. "

            # Agregar características específicas
            if obj_type == "exoplanet":
                if obj.get('star'):
                    text += f"Orbita la estrella {obj['star']}. "
                if obj.get('mass'):
                    text += f"Tiene masa de {obj['mass']:.2f} masas terrestres. "
                if obj.get('radius'):
                    text += f"Radio de {obj['radius']:.2f} radios terrestres. "
                if obj.get('period'):
                    text += f"Período orbital: {obj['period']:.1f} días. "
                if obj.get('temperature'):
                    text += f"Temperatura: {obj['temperature']:.0f} K. "
                if obj.get('distance'):
                    text += f"Distancia a la Tierra: {obj['distance']:.1f} años luz. "
                if obj.get('habitable'):
                    text += "Es potencialmente habitable. "
                if obj.get('is_anomaly'):
                    text += "Presenta características anómalas. "

            elif obj_type in ["comet", "asteroid"]:
                if obj.get('diameter'):
                    text += f"Diámetro aproximado: {obj['diameter']:.1f} km. "
                if obj.get('semi_major_axis'):
                    text += f"Semieje mayor: {obj['semi_major_axis']:.3f} UA. "
                if obj.get('eccentricity'):
                    text += f"Excentricidad: {obj['eccentricity']:.3f}. "
                if obj.get('period'):
                    text += f"Período orbital: {obj['period']:.1f} años. "

            elif obj_type == "meteorite":
                if obj.get('mass'):
                    text += f"Masa: {obj['mass']:.1f} kg. "
                if obj.get('classification'):
                    text += f"Clasificación: {obj['classification']}. "
                if obj.get('year'):
                    text += f"Caído en {obj['year']}. "

            # Agregar fuente de datos
            if obj.get('data_source'):
                text += f"Fuente: {obj['data_source']}. "

            # Agregar timestamp
            if obj.get('last_updated'):
                text += f"Última actualización: {obj['last_updated'][:10]}. "

            texts.append(text)

        embeddings = self.model.encode(texts)
        logger.info("✅ Embeddings generados correctamente")
        return embeddings.tolist()

    def intelligent_update_database(self, data: List[Dict[str, Any]],
                                  embeddings: List[List[float]],
                                  patterns: Dict[str, Any]):
        """
        Actualización inteligente de la base de datos con deduplicación y merge
        """
        logger.info("💾 Iniciando actualización inteligente de base de datos...")

        try:
            # Obtener objetos existentes
            existing_ids = set()
            try:
                existing = self.collection.get(include=['metadatas'])
                existing_ids = set(existing['ids']) if existing['ids'] else set()
            except:
                pass

            logger.info(f"📊 Objetos existentes: {len(existing_ids)}")

            # Preparar datos para inserción
            ids = []
            metadatas = []
            new_embeddings = []

            for i, obj in enumerate(data):
                obj_id = obj['name']

                # Verificar si ya existe
                if obj_id in existing_ids:
                    # Merge con datos existentes
                    self._merge_existing_object(obj_id, obj)
                    self.ingestion_stats['updated_objects'] += 1
                    continue

                # Nuevo objeto
                metadata = obj.copy()

                # Agregar información de patrones
                cluster_id = patterns.get('clusters', [])[i] if i < len(patterns.get('clusters', [])) else -1
                metadata['cluster_id'] = cluster_id

                # Convertir tipos para ChromaDB
                for key, value in metadata.items():
                    if value is None:
                        metadata[key] = "N/A"
                    elif isinstance(value, bool):
                        metadata[key] = str(value)
                    elif not isinstance(value, (str, int, float)):
                        metadata[key] = str(value)

                ids.append(obj_id)
                metadatas.append(metadata)
                new_embeddings.append(embeddings[i])
                self.ingestion_stats['new_objects'] += 1

            # Insertar nuevos objetos
            if ids:
                batch_size = 100
                for j in range(0, len(ids), batch_size):
                    end_idx = min(j + batch_size, len(ids))
                    self.collection.add(
                        embeddings=new_embeddings[j:end_idx],
                        metadatas=metadatas[j:end_idx],
                        ids=ids[j:end_idx]
                    )
                    logger.info(f"📦 Insertado lote {j//batch_size + 1}: {end_idx-j} objetos")

            self.ingestion_stats['total_objects'] = len(data)

            logger.info(f"✅ Base de datos actualizada: {self.ingestion_stats['new_objects']} nuevos, {self.ingestion_stats['updated_objects']} actualizados")

        except Exception as e:
            logger.error(f"❌ Error actualizando base de datos: {e}")

    def _merge_existing_object(self, obj_id: str, new_data: Dict[str, Any]):
        """Merge inteligente de datos existentes con nuevos"""
        try:
            existing = self.collection.get(ids=[obj_id], include=['metadatas'])
            if existing and existing['metadatas']:
                existing_metadata = existing['metadatas'][0]

                # Merge strategy: prefer newer data, but keep historical data
                merged = existing_metadata.copy()
                merged.update(new_data)

                # Update timestamp
                merged['last_updated'] = datetime.now().isoformat()

                # Update in database
                self.collection.update(
                    ids=[obj_id],
                    metadatas=[merged]
                )

        except Exception as e:
            logger.warning(f"Error merging object {obj_id}: {e}")

    def run_intelligent_ingestion(self):
        """
        Ejecución completa del sistema de ingesta inteligente
        """
        start_time = datetime.now()
        logger.info("🚀 Iniciando ingesta inteligente completa...")

        try:
            # 1. Recolección inteligente de datos
            raw_data = self.intelligent_data_collection()

            if not raw_data:
                logger.warning("No se pudieron recolectar datos")
                return

            # 2. Preprocesamiento inteligente
            processed_data = self.intelligent_preprocessing(raw_data)

            if not processed_data:
                logger.warning("No se pudieron procesar los datos")
                return

            # 3. Descubrimiento de patrones
            patterns = self.pattern_discovery(processed_data)

            # 4. Generación de embeddings
            embeddings = self.create_embeddings(processed_data)

            # 5. Actualización inteligente de BD
            self.intelligent_update_database(processed_data, embeddings, patterns)

            # 6. Reporte final
            self._generate_ingestion_report(start_time)

        except Exception as e:
            logger.error(f"❌ Error en ingesta inteligente: {e}")
            raise

    def _generate_ingestion_report(self, start_time: datetime):
        """Genera reporte detallado de la ingesta"""
        duration = datetime.now() - start_time

        report = f"""
🤖 REPORTE DE INGESTA INTELIGENTE COMPLETADO
{'='*50}
⏱️  Duración: {duration.total_seconds():.1f} segundos
📊 Objetos totales procesados: {self.ingestion_stats['total_objects']}
🆕 Objetos nuevos: {self.ingestion_stats['new_objects']}
🔄 Objetos actualizados: {self.ingestion_stats['updated_objects']}
🔍 Anomalías detectadas: {self.ingestion_stats['anomalies_detected']}
🎯 Patrones descubiertos: {self.ingestion_stats['patterns_discovered']}
💾 Base de datos: {os.path.abspath('./chroma_db')}

✅ Ingesta completada exitosamente usando arquitectura agentica completa
"""

        logger.info(report)

        # Guardar reporte en archivo
        report_file = f"ingestion_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, 'w') as f:
            f.write(report)

        logger.info(f"📄 Reporte guardado en: {report_file}")

if __name__ == "__main__":
    system = IntelligentIngestionSystem()
    system.run_intelligent_ingestion()
    def __init__(self):
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.client.get_or_create_collection(name="exoplanets")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')  # Modelo ligero para embeddings

    def create_sample_data(self) -> List[Dict[str, Any]]:
        """Descargar y procesar datos de múltiples fuentes de la NASA"""
        all_objects = []
        
        # 1. Exoplanetas del NASA Exoplanet Archive
        print("📡 Descargando exoplanetas...")
        exoplanets = self._download_exoplanets()
        all_objects.extend(exoplanets)
        
        # 2. Cometas y asteroides del NASA Small-Body Database
        print("☄️ Descargando cometas y asteroides...")
        small_bodies = self._download_small_bodies()
        all_objects.extend(small_bodies)
        
        # 3. Meteoritos de la NASA Meteorite Landings
        print("🌠 Descargando meteoritos...")
        meteorites = self._download_meteorites()
        all_objects.extend(meteorites)
        
        print(f"✅ Descargados {len(all_objects)} objetos celestes en total.")
        return all_objects
        
    def _download_exoplanets(self) -> List[Dict[str, Any]]:
        """Descargar exoplanetas del NASA Exoplanet Archive"""
        url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+pl_name,hostname,pl_bmasse,pl_rade,pl_orbper,pl_eqt,gaia_dist,pl_habitable+from+ps&format=csv"
        
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            csv_data = csv.DictReader(io.StringIO(response.text))
            exoplanets = []
            
            for row in csv_data:
                try:
                    planet = {
                        "name": row.get("pl_name", "").strip(),
                        "star": row.get("hostname", "").strip(),
                        "mass": float(row.get("pl_bmasse", 0) or 0),
                        "radius": float(row.get("pl_rade", 0) or 0),
                        "period": float(row.get("pl_orbper", 0) or 0),
                        "temperature": float(row.get("pl_eqt", 0) or 0),
                        "distance": float(row.get("gaia_dist", 0) or 0),
                        "habitable": row.get("pl_habitable", "0") == "1",
                        "object_type": "exoplanet",
                        "description": f"Exoplaneta {row.get('pl_name', '')} orbitando {row.get('hostname', '')}"
                    }
                    
                    if (planet["name"] and planet["star"] and 
                        planet["mass"] > 0 and planet["radius"] > 0 and 
                        planet["distance"] > 0):
                        
                        planet["distance"] = round(planet["distance"] * 3.08568, 1)
                        exoplanets.append(planet)
                        
                        if len(exoplanets) >= 200:  # Limitar para no sobrecargar
                            break
                            
                except (ValueError, KeyError):
                    continue
            
            print(f"✅ Descargados {len(exoplanets)} exoplanetas.")
            return exoplanets
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error descargando exoplanetas: {e}")
            print("🔄 Usando datos de respaldo...")
            return self._backup_exoplanets()
    
    def _backup_exoplanets(self) -> List[Dict[str, Any]]:
        """Datos de respaldo para exoplanetas"""
        return [
            {
                "name": "Kepler-186f",
                "star": "Kepler-186",
                "mass": 1.4,
                "radius": 1.1,
                "period": 130,
                "temperature": 188,
                "distance": 582,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Primer exoplaneta del tamaño de la Tierra en zona habitable"
            },
            {
                "name": "TRAPPIST-1e",
                "star": "TRAPPIST-1",
                "mass": 0.77,
                "radius": 0.91,
                "period": 6.1,
                "temperature": 251,
                "distance": 39.5,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Exoplaneta rocoso en sistema TRAPPIST-1"
            },
            {
                "name": "Proxima Centauri b",
                "star": "Proxima Centauri",
                "mass": 1.3,
                "radius": 1.1,
                "period": 11.2,
                "temperature": 234,
                "distance": 4.2,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Exoplaneta más cercano a la Tierra"
            },
            {
                "name": "Gliese 581g",
                "star": "Gliese 581",
                "mass": 3.1,
                "radius": 1.5,
                "period": 37,
                "temperature": 216,
                "distance": 20.3,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Exoplaneta en zona habitable de Gliese 581"
            },
            {
                "name": "Kepler-22b",
                "star": "Kepler-22",
                "mass": 2.4,
                "radius": 2.4,
                "period": 290,
                "temperature": 262,
                "distance": 619,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Primer exoplaneta confirmado en zona habitable"
            },
            {
                "name": "Kepler-452b",
                "star": "Kepler-452",
                "mass": 5.0,
                "radius": 1.6,
                "period": 385,
                "temperature": 265,
                "distance": 1402,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Exoplaneta similar a la Tierra en zona habitable"
            },
            {
                "name": "Kepler-442b",
                "star": "Kepler-442",
                "mass": 2.3,
                "radius": 1.3,
                "period": 112,
                "temperature": 233,
                "distance": 1115,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Exoplaneta con alta probabilidad de ser habitable"
            },
            {
                "name": "HD 209458 b",
                "star": "HD 209458",
                "mass": 0.69,
                "radius": 1.38,
                "period": 3.5,
                "temperature": 1450,
                "distance": 159,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Primer exoplaneta con atmósfera detectada"
            },
            {
                "name": "WASP-12b",
                "star": "WASP-12",
                "mass": 1.41,
                "radius": 1.9,
                "period": 1.1,
                "temperature": 2525,
                "distance": 871,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Júpiter caliente con atmósfera evaporándose"
            },
            {
                "name": "HD 189733 b",
                "star": "HD 189733",
                "mass": 1.13,
                "radius": 1.13,
                "period": 2.2,
                "temperature": 1200,
                "distance": 64.5,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Exoplaneta con lluvia de vidrio"
            },
            {
                "name": "55 Cancri e",
                "star": "55 Cancri",
                "mass": 8.0,
                "radius": 2.0,
                "period": 0.7,
                "temperature": 2700,
                "distance": 41,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Super-Tierra con superficie de lava"
            },
            {
                "name": "CoRoT-7b",
                "star": "CoRoT-7",
                "mass": 4.8,
                "radius": 1.7,
                "period": 0.85,
                "temperature": 1800,
                "distance": 489,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Uno de los exoplanetas más densos conocidos"
            },
            {
                "name": "GJ 1214 b",
                "star": "GJ 1214",
                "mass": 6.5,
                "radius": 2.7,
                "period": 1.6,
                "temperature": 604,
                "distance": 48,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Mini-Neptuno con atmósfera rica en agua"
            },
            {
                "name": "Kepler-11b",
                "star": "Kepler-11",
                "mass": 1.9,
                "radius": 1.8,
                "period": 10.3,
                "temperature": 283,
                "distance": 613,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta rocoso en sistema multiplanetario"
            },
            {
                "name": "Kepler-11c",
                "star": "Kepler-11",
                "mass": 2.9,
                "radius": 3.0,
                "period": 13.0,
                "temperature": 259,
                "distance": 613,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta gaseoso en sistema Kepler-11"
            },
            {
                "name": "Kepler-11d",
                "star": "Kepler-11",
                "mass": 7.3,
                "radius": 3.4,
                "period": 22.7,
                "temperature": 214,
                "distance": 613,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta Neptuno en sistema Kepler-11"
            },
            {
                "name": "Kepler-11e",
                "star": "Kepler-11",
                "mass": 8.0,
                "radius": 4.5,
                "period": 31.0,
                "temperature": 188,
                "distance": 613,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta gaseoso en sistema Kepler-11"
            },
            {
                "name": "Kepler-11f",
                "star": "Kepler-11",
                "mass": 2.3,
                "radius": 2.5,
                "period": 46.7,
                "temperature": 162,
                "distance": 613,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta Neptuno en sistema Kepler-11"
            },
            {
                "name": "WASP-17b",
                "star": "WASP-17",
                "mass": 0.49,
                "radius": 1.99,
                "period": 3.7,
                "temperature": 1550,
                "distance": 1000,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta con órbita retrógrada"
            },
            {
                "name": "HAT-P-7b",
                "star": "HAT-P-7",
                "mass": 1.8,
                "radius": 1.42,
                "period": 2.2,
                "temperature": 2130,
                "distance": 1044,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Júpiter caliente con atmósfera inflada"
            },
            {
                "name": "Kepler-10b",
                "star": "Kepler-10",
                "mass": 3.7,
                "radius": 1.4,
                "period": 0.84,
                "temperature": 1830,
                "distance": 564,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Primera super-Tierra confirmada"
            },
            {
                "name": "Kepler-78b",
                "star": "Kepler-78",
                "mass": 1.7,
                "radius": 1.2,
                "period": 0.36,
                "temperature": 2300,
                "distance": 400,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta rocoso orbitando una estrella similar al Sol"
            },
            {
                "name": "Kepler-36b",
                "star": "Kepler-36",
                "mass": 4.5,
                "radius": 1.5,
                "period": 13.8,
                "temperature": 890,
                "distance": 1520,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta rocoso en sistema con densidades extremas"
            },
            {
                "name": "Kepler-36c",
                "star": "Kepler-36",
                "mass": 8.1,
                "radius": 3.7,
                "period": 16.2,
                "temperature": 800,
                "distance": 1520,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Planeta gaseoso menos denso que el agua"
            },
            {
                "name": "OGLE-2005-BLG-390Lb",
                "star": "OGLE-2005-BLG-390L",
                "mass": 5.5,
                "radius": None,
                "period": None,
                "temperature": None,
                "distance": 21500,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Primer exoplaneta descubierto por microlente gravitacional"
            },
            {
                "name": "PSR B1257+12 b",
                "star": "PSR B1257+12",
                "mass": 0.02,
                "radius": None,
                "period": 25.3,
                "temperature": None,
                "distance": 980,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Primer exoplaneta descubierto orbitando un púlsar"
            },
            {
                "name": "PSR B1257+12 c",
                "star": "PSR B1257+12",
                "mass": 0.013,
                "radius": None,
                "period": 66.5,
                "temperature": None,
                "distance": 980,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Segundo planeta orbitando el púlsar PSR B1257+12"
            },
            {
                "name": "Kepler-283c",
                "star": "Kepler-283",
                "mass": 2.2,
                "radius": 1.8,
                "period": 92.7,
                "temperature": 195,
                "distance": 1650,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Super-Tierra en zona habitable potencial"
            },
            {
                "name": "Kepler-61b",
                "star": "Kepler-61",
                "mass": 6.0,
                "radius": 2.2,
                "period": 59.9,
                "temperature": 273,
                "distance": 1060,
                "habitable": False,
                "object_type": "exoplanet",
                "description": "Mini-Neptuno en zona habitable"
            },
            {
                "name": "Kepler-62e",
                "star": "Kepler-62",
                "mass": 4.5,
                "radius": 1.6,
                "period": 122.4,
                "temperature": 270,
                "distance": 1200,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Super-Tierra en zona habitable del sistema Kepler-62"
            },
            {
                "name": "Kepler-62f",
                "star": "Kepler-62",
                "mass": 2.8,
                "radius": 1.4,
                "period": 267.3,
                "temperature": 208,
                "distance": 1200,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Planeta rocoso en zona habitable del sistema Kepler-62"
            },
            {
                "name": "Kepler-69c",
                "star": "Kepler-69",
                "mass": 2.1,
                "radius": 1.7,
                "period": 242.5,
                "temperature": 299,
                "distance": 2430,
                "habitable": True,
                "object_type": "exoplanet",
                "description": "Super-Tierra en zona habitable"
            }
        ]
    
    def _download_small_bodies(self) -> List[Dict[str, Any]]:
        """Descargar cometas y asteroides del NASA Small-Body Database"""
        try:
            print("🌌 Intentando descargar datos en tiempo real...")
            small_bodies = []
            
            # API del Small-Body Database para cometas
            try:
                # Usar una búsqueda más simple sin orbit_class
                comet_url = "https://ssd-api.jpl.nasa.gov/sbdb.api?fields=full_name,diameter,a,e,i&limit=10"
                response = requests.get(comet_url, timeout=30)
                response.raise_for_status()
                comet_data = response.json()
                
                if 'data' in comet_data and comet_data['data']:
                    for item in comet_data['data'][:10]:  # Limitar a 10
                        try:
                            name = item[0] if len(item) > 0 else "Unknown Comet"
                            diameter = float(item[1]) if len(item) > 1 and item[1] else None
                            semi_major_axis = float(item[2]) if len(item) > 2 and item[2] else None
                            eccentricity = float(item[3]) if len(item) > 3 and item[3] else None
                            inclination = float(item[4]) if len(item) > 4 and item[4] else None
                            
                            # Calcular período aproximado
                            period = None
                            if semi_major_axis:
                                period = round((semi_major_axis ** 3) ** 0.5 * 365.25, 1)
                            
                            small_bodies.append({
                                "name": name,
                                "object_type": "comet",
                                "mass": None,
                                "radius": diameter / 2 if diameter else None,
                                "period": period,
                                "temperature": None,
                                "distance": semi_major_axis,
                                "habitable": False,
                                "description": f"Cometa. Diámetro: {diameter} km" if diameter else "Cometa"
                            })
                        except (ValueError, IndexError):
                            continue
            except Exception as e:
                print(f"⚠️ Error descargando cometas: {e}")
            
            # API para asteroides
            try:
                asteroid_url = "https://ssd-api.jpl.nasa.gov/sbdb.api?fields=full_name,diameter,a,e,i&limit=15"
                response = requests.get(asteroid_url, timeout=30)
                response.raise_for_status()
                asteroid_data = response.json()
                
                if 'data' in asteroid_data and asteroid_data['data']:
                    for item in asteroid_data['data'][:15]:  # Limitar a 15
                        try:
                            name = item[0] if len(item) > 0 else "Unknown Asteroid"
                            diameter = float(item[1]) if len(item) > 1 and item[1] else None
                            semi_major_axis = float(item[2]) if len(item) > 2 and item[2] else None
                            eccentricity = float(item[3]) if len(item) > 3 and item[3] else None
                            inclination = float(item[4]) if len(item) > 4 and item[4] else None
                            
                            # Calcular período
                            period = None
                            if semi_major_axis:
                                period = round((semi_major_axis ** 3) ** 0.5 * 365.25, 1)
                            
                            small_bodies.append({
                                "name": name,
                                "object_type": "asteroid",
                                "mass": None,
                                "radius": diameter / 2 if diameter else None,
                                "period": period,
                                "temperature": None,
                                "distance": semi_major_axis,
                                "habitable": False,
                                "description": f"Asteroide. Diámetro: {diameter} km" if diameter else "Asteroide"
                            })
                        except (ValueError, IndexError):
                            continue
            except Exception as e:
                print(f"⚠️ Error descargando asteroides: {e}")
            
            if small_bodies:
                print(f"✅ Descargados {len(small_bodies)} cuerpos menores de la NASA.")
                return small_bodies
            else:
                print("❌ No se pudieron descargar datos en tiempo real, usando respaldo...")
                return self._backup_small_bodies()
                
        except Exception as e:
            print(f"❌ Error general descargando cuerpos menores: {e}")
            return self._backup_small_bodies()
    
    def _backup_small_bodies(self) -> List[Dict[str, Any]]:
        """Datos de respaldo para cuerpos menores"""
        return [
            {
                "name": "1P/Halley",
                "object_type": "comet",
                "mass": None,
                "radius": 5.5,
                "period": 2520,
                "temperature": None,
                "distance": None,
                "habitable": False,
                "description": "Cometa Halley, uno de los más famosos"
            },
            {
                "name": "(1) Ceres",
                "object_type": "asteroid",
                "mass": 9.4e20,
                "radius": 473,
                "period": 1680,
                "temperature": 167,
                "distance": 2.8,
                "habitable": False,
                "description": "El asteroide más grande del cinturón de asteroides"
            }
        ]
    
    def _download_meteorites(self) -> List[Dict[str, Any]]:
        """Descarga datos de meteoritos desde NASA API"""
        try:
            print("🌠 Descargando datos de meteoritos desde NASA...")
            url = "https://data.nasa.gov/resource/y77d-th95.json"
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            meteorites_data = response.json()
            meteorites = []
            
            for item in meteorites_data[:100]:  # Limitar a 100 para evitar sobrecarga
                try:
                    meteorite = {
                        "name": item.get("name", "Unknown"),
                        "object_type": "meteorite",
                        "mass": float(item.get("mass_g", 0)) / 1000 if item.get("mass_g") else None,  # Convertir a kg
                        "radius": None,  # Meteoritos no tienen radio definido
                        "period": None,
                        "temperature": None,
                        "distance": None,
                        "habitable": False,
                        "description": f"Meteorito encontrado en {item.get('recclass', 'Unknown')} - {item.get('fall', 'Unknown')}",
                        "location": item.get("reclat") and item.get("reclong") and f"{item.get('reclat')}, {item.get('reclong')}",
                        "year": item.get("year", "").split("-")[0] if item.get("year") else None
                    }
                    meteorites.append(meteorite)
                except (ValueError, KeyError) as e:
                    print(f"⚠️ Error procesando meteorito {item.get('name', 'Unknown')}: {e}")
                    continue
            
            print(f"✅ Descargados {len(meteorites)} meteoritos.")
            return meteorites
            
        except Exception as e:
            print(f"❌ Error descargando meteoritos: {e}")
            print("🔄 Usando datos de respaldo...")
            return self._backup_meteorites()
    
    def _backup_meteorites(self) -> List[Dict[str, Any]]:
        """Datos de respaldo para meteoritos"""
        return [
            {
                "name": "Allende",
                "object_type": "meteorite",
                "mass": 2000,
                "radius": None,
                "period": None,
                "temperature": None,
                "distance": None,
                "habitable": False,
                "description": "Meteorito carbonáceo caído en México en 1969",
                "location": "26.9667, -105.3167",
                "year": "1969"
            },
            {
                "name": "Hoba",
                "object_type": "meteorite",
                "mass": 60000,
                "radius": None,
                "period": None,
                "temperature": None,
                "distance": None,
                "habitable": False,
                "description": "El meteorito de hierro más grande conocido",
                "location": "-19.5833, 17.9167",
                "year": "1920"
            }
        ]

    def create_embeddings(self, data: List[Dict[str, Any]]) -> List[List[float]]:
        """Generar embeddings para los datos usando sentence-transformers"""
        texts = []
        for obj in data:
            # Crear texto descriptivo para embedding basado en el tipo de objeto
            obj_type = obj.get("object_type", "unknown")
            
            if obj_type == "exoplanet":
                text = f"{obj['name']} es un exoplaneta orbitando {obj['star']}. "
                if obj.get('mass'):
                    text += f"Tiene masa de {obj['mass']} masas terrestres. "
                if obj.get('radius'):
                    text += f"Radio de {obj['radius']} radios terrestres. "
                if obj.get('period'):
                    text += f"Período orbital: {obj['period']} días. "
                if obj.get('temperature'):
                    text += f"Temperatura: {obj['temperature']} K. "
                if obj.get('distance'):
                    text += f"Distancia a la Tierra: {obj['distance']} años luz. "
                text += f"¿Habitable? {'Sí' if obj.get('habitable') else 'No'}. "
                
            elif obj_type == "comet":
                text = f"{obj['name']} es un cometa. "
                if obj.get('radius'):
                    text += f"Radio aproximado: {obj['radius']} km. "
                if obj.get('period'):
                    text += f"Período orbital: {obj['period']} años. "
                    
            elif obj_type == "asteroid":
                text = f"{obj['name']} es un asteroide. "
                if obj.get('mass'):
                    text += f"Masa: {obj['mass']} kg. "
                if obj.get('radius'):
                    text += f"Radio: {obj['radius']} km. "
                if obj.get('period'):
                    text += f"Período orbital: {obj['period']} días. "
                if obj.get('distance'):
                    text += f"Distancia al Sol: {obj['distance']} UA. "
                    
            elif obj_type == "meteorite":
                text = f"{obj['name']} es un meteorito. "
                if obj.get('mass'):
                    text += f"Masa: {obj['mass']} kg. "
                    
            else:
                text = f"{obj['name']} es un objeto celeste. "
                
            text += obj.get('description', '')
            texts.append(text)

        embeddings = self.model.encode(texts)
        return embeddings.tolist()

    def create_relationships(self, data: List[Dict[str, Any]]) -> Dict[str, List[str]]:
        """Crear relaciones básicas entre objetos celestes"""
        relationships = {}

        # Agrupar por tipo de objeto
        type_groups = {}
        star_groups = {}
        
        for obj in data:
            obj_type = obj.get("object_type", "unknown")
            if obj_type not in type_groups:
                type_groups[obj_type] = []
            type_groups[obj_type].append(obj['name'])
            
            # Para exoplanetas, agrupar por estrella
            if obj_type == "exoplanet" and obj.get('star'):
                star = obj['star']
                if star not in star_groups:
                    star_groups[star] = []
                star_groups[star].append(obj['name'])

        # Crear relaciones
        for obj in data:
            name = obj['name']
            obj_type = obj.get("object_type", "unknown")
            related = []

            # Objetos del mismo tipo
            if obj_type in type_groups:
                related.extend([o for o in type_groups[obj_type] if o != name][:5])  # Máximo 5 del mismo tipo

            # Para exoplanetas: del mismo sistema
            if obj_type == "exoplanet" and obj.get('star') in star_groups:
                star = obj['star']
                related.extend([p for p in star_groups[star] if p != name])

            # Para exoplanetas: habitables similares
            if obj_type == "exoplanet" and obj.get('habitable'):
                related.extend([p['name'] for p in data 
                              if p.get('object_type') == 'exoplanet' and 
                              p.get('habitable') and p['name'] != name][:3])

            relationships[name] = list(set(related))  # Remover duplicados

        return relationships

    def ingest_data(self):
        """Proceso completo de ingesta"""
        print("🚀 Iniciando ingesta masiva de datos...")

        # Crear datos de ejemplo
        print("📊 Obteniendo datos de exoplanetas...")
        data = self.create_sample_data()

        # Generar embeddings
        print(f"🧠 Generando embeddings para {len(data)} exoplanetas...")
        embeddings = self.create_embeddings(data)

        # Crear relaciones
        print("🔗 Creando relaciones...")
        relationships = self.create_relationships(data)

        # Preparar datos para ChromaDB
        ids = [planet['name'] for planet in data]
        metadatas = []
        for planet in data:
            metadata = planet.copy()
            # Agregar relaciones
            metadata['relationships'] = relationships.get(planet['name'], [])
            # Convertir lista de relaciones a string separado por comas
            if isinstance(metadata['relationships'], list):
                metadata['relationships'] = ','.join(metadata['relationships'])
            # Convertir tipos no serializables y None
            for key, value in metadata.items():
                if value is None:
                    metadata[key] = "N/A"
                elif isinstance(value, bool):
                    metadata[key] = str(value)
                elif not isinstance(value, (str, int, float)):
                    metadata[key] = str(value)
            metadatas.append(metadata)

        # Insertar en ChromaDB en lotes para mejor rendimiento
        print("💾 Insertando datos en ChromaDB...")
        batch_size = 100
        for i in range(0, len(data), batch_size):
            end_idx = min(i + batch_size, len(data))
            batch_embeddings = embeddings[i:end_idx]
            batch_metadatas = metadatas[i:end_idx]
            batch_ids = ids[i:end_idx]
            
            self.collection.add(
                embeddings=batch_embeddings,
                metadatas=batch_metadatas,
                ids=batch_ids
            )
            print(f"  📦 Insertado lote {i//batch_size + 1}/{(len(data)-1)//batch_size + 1} ({end_idx}/{len(data)})")

        print(f"✅ Ingesta completada. {len(data)} objetos celestes insertados.")
        print(f"📁 Base de datos guardada en: {os.path.abspath('./chroma_db')}")

        # Mostrar resumen por tipo
        type_counts = {}
        for obj in data:
            obj_type = obj.get('object_type', 'unknown')
            type_counts[obj_type] = type_counts.get(obj_type, 0) + 1
        
        print("📊 Resumen por tipo de objeto:")
        for obj_type, count in type_counts.items():
            emoji = {"exoplanet": "🪐", "comet": "☄️", "asteroid": "🪨", "meteorite": "🌠"}.get(obj_type, "❓")
            print(f"  {emoji} {obj_type.capitalize()}: {count}")
        
        # Estadísticas específicas
        exoplanets = [obj for obj in data if obj.get('object_type') == 'exoplanet']
        if exoplanets:
            habitable = sum(1 for p in exoplanets if p.get('habitable'))
            avg_mass = np.mean([p.get('mass', 0) for p in exoplanets if p.get('mass')])
            avg_distance = np.mean([p.get('distance', 0) for p in exoplanets if p.get('distance')])
            print(f"🌍 Exoplanetas habitables: {habitable}")
            print(f"📊 Masa promedio exoplanetas: {avg_mass:.1f} masas terrestres")
            print(f"📏 Distancia promedio exoplanetas: {avg_distance:.1f} años luz")

if __name__ == "__main__":
    ingester = InitialDataIngester()
    ingester.ingest_data()