import asyncio
import aiohttp
import json
from typing import List, Dict, Optional, Any, Tuple
import logging
from datetime import datetime, timedelta
from dataclasses import dataclass, field
import random
from src.agents.nasa_api_client import NASAAPIClient, NASAEndpoint, NASAAPIConfig
from src.config.settings import config
from src.utils.monitoring import monitor_agent

@dataclass
class DataCollectionMetrics:
    """Métricas detalladas para monitorear la recolección de datos"""
    planets_collected: int = 0
    api_calls_made: int = 0
    collection_duration: float = 0.0
    errors_encountered: int = 0
    new_planets: int = 0
    updated_planets: int = 0
    data_sources: Dict[str, int] = field(default_factory=dict)

@dataclass
class CollectionState:
    """Estado persistente del proceso de recolección"""
    last_successful_run: Optional[datetime] = None
    last_planet_count: int = 0
    processed_planet_ids: set = field(default_factory=set)
    error_count: int = 0

class CosmicArchivist:
    """
    Agente especializado en la recolección robusta y eficiente de datos de exoplanetas.
    
    Características principales:
    - Recolección asíncrona concurrente de múltiples fuentes
    - Procesamiento incremental inteligente
    - Manejo robusto de errores y reintentos
    - Persistencia de estado entre ejecuciones
    - Validación completa de datos
    """
    
    def __init__(self, nasa_config: NASAAPIConfig):
        self.nasa_client = NASAAPIClient(nasa_config)
        self.logger = logging.getLogger(__name__)
        self.metrics = DataCollectionMetrics()
        self.state = CollectionState()
        self.state_file = Path("state/collection_state.json")
        
        # Cargar estado previo si existe
        self._load_state()
    
    def _load_state(self):
        """Carga el estado previo de la recolección"""
        try:
            if self.state_file.exists():
                with open(self.state_file, 'r') as f:
                    state_data = json.load(f)
                    self.state.last_successful_run = (
                        datetime.fromisoformat(state_data['last_successful_run'])
                        if state_data.get('last_successful_run') else None
                    )
                    self.state.last_planet_count = state_data.get('last_planet_count', 0)
                    self.state.processed_planet_ids = set(state_data.get('processed_planet_ids', []))
                    self.state.error_count = state_data.get('error_count', 0)
                self.logger.info("Estado anterior cargado correctamente")
        except Exception as e:
            self.logger.warning(f"Error cargando estado: {e}")
    
    def _save_state(self):
        """Guarda el estado actual de la recolección"""
        try:
            self.state_file.parent.mkdir(exist_ok=True)
            state_data = {
                'last_successful_run': (
                    self.state.last_successful_run.isoformat()
                    if self.state.last_successful_run else None
                ),
                'last_planet_count': self.state.last_planet_count,
                'processed_planet_ids': list(self.state.processed_planet_ids),
                'error_count': self.state.error_count
            }
            with open(self.state_file, 'w') as f:
                json.dump(state_data, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error guardando estado: {e}")
    
    @monitor_agent("cosmic_archivist")
    async def collect_daily_updates(self) -> Tuple[List[Dict[str, Any]], DataCollectionMetrics]:
        """
        Recolecta datos actualizados de todas las fuentes de la NASA.
        Implementa procesamiento incremental para máxima eficiencia.
        
        Returns:
            Tupla con (datos recolectados, métricas de la ejecución)
        """
        start_time = datetime.now()
        self.logger.info("🚀 Iniciando recolección diaria de datos de exoplanetas")
        
        try:
            async with self.nasa_client:
                # Determinar fecha para actualización incremental
                since_date = self._get_incremental_update_date()
                
                # Recolección concurrente de múltiples fuentes
                collection_tasks = [
                    self._collect_exoplanet_data(since_date),
                    self._collect_near_earth_objects(),
                    self._collect_small_bodies_data()
                ]
                
                results = await asyncio.gather(
                    *collection_tasks, 
                    return_exceptions=True
                )
                
                # Procesar resultados y manejar errores individuales
                all_planets_data = self._process_collection_results(results)
                
                # Actualizar métricas y estado
                self.metrics.collection_duration = (datetime.now() - start_time).total_seconds()
                self.metrics.planets_collected = len(all_planets_data)
                self.state.last_successful_run = datetime.now()
                
                self.logger.info(
                    f"✅ Recolección completada: {len(all_planets_data)} planetas procesados "
                    f"(muestra aleatoria) en {self.metrics.collection_duration:.2f}s"
                )
                
                # Guardar estado actualizado
                self._save_state()
                
                return all_planets_data, self.metrics
                
        except Exception as e:
            self.metrics.errors_encountered += 1
            self.logger.error(f"❌ Error en recolección diaria: {e}")
            raise
    
    async def _collect_exoplanet_data(self, since_date: Optional[datetime] = None) -> List[Dict]:
        """
        Recupera datos del NASA Exoplanet Archive con filtros avanzados
        y procesamiento incremental. Usa muestreo aleatorio para variedad.
        """
        self.logger.info("📡 Conectando con NASA Exoplanet Archive...")
        
        # Generar parámetros aleatorios para obtener diferentes subconjuntos
        # Por ahora usar consulta básica - implementar muestreo aleatorio más tarde
        sample_size = random.randint(500, 1500)  # Entre 500 y 1500 planetas por ejecución
        
        self.logger.info(f"🎲 Muestreo aleatorio preparado: límite={sample_size} planetas (implementación pendiente)")
        
        params = {
            "query": " ".join([
                "select " + ",".join([
                    "pl_name", "pl_bmassj", "pl_radj", "pl_orbper", 
                    "pl_eqt", "sy_dist", "disc_year"
                ]),
                "from pscomppars",
                "where pl_name is not null and pl_radj > 0"
            ]),
            "format": "json"
        }
        
        # Nota: El filtro de fecha se omite por ahora hasta encontrar la columna correcta
        # if since_date:
        #     params["query"] += f" and rowupdate > '{since_date.isoformat()}'"
        
        try:
            data = await self.nasa_client.make_request(
                NASAEndpoint.EXOPLANET_ARCHIVE,
                params
            )
            
            if data:
                transformed_data = self._transform_exoplanet_data(data)
                
                # Aplicar muestreo aleatorio en Python para obtener variedad
                if len(transformed_data) > sample_size:
                    transformed_data = random.sample(transformed_data, sample_size)
                    self.logger.info(f"🎲 Muestreo aplicado: {sample_size} planetas seleccionados aleatoriamente de {len(transformed_data) + sample_size}")
                else:
                    self.logger.info(f"🎲 Muestreo no aplicado: solo {len(transformed_data)} planetas disponibles")
                
                self.metrics.data_sources['exoplanet_archive'] = len(transformed_data)
                self.logger.info(f"📊 Datos de exoplanetas (muestra aleatoria): {len(transformed_data)} registros")
                return transformed_data
            else:
                self.logger.warning("No se recibieron datos del Exoplanet Archive")
                return []
                
        except Exception as e:
            self.logger.error(f"Error recolectando datos de exoplanetas: {e}")
            return []
    
    async def _collect_near_earth_objects(self) -> List[Dict]:
        """
        Recupera datos de objetos cercanos a la Tierra (NEOs) de NeoWS API.
        """
        self.logger.info("🌍 Conectando con NASA NeoWS API...")
        
        try:
            # Obtener NEOs para la semana actual
            start_date = datetime.now().strftime("%Y-%m-%d")
            end_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            
            data = await self.nasa_client.make_request(
                NASAEndpoint.NEO_WSS,
                {
                    "start_date": start_date,
                    "end_date": end_date
                }
            )
            
            if data and 'near_earth_objects' in data:
                neo_data = data['near_earth_objects']
                transformed_data = self._transform_neo_data(neo_data)
                self.metrics.data_sources['neows'] = len(transformed_data)
                self.logger.info(f"🛰️ Datos NEO: {len(transformed_data)} objetos")
                return transformed_data
            else:
                self.logger.warning("No se recibieron datos de NeoWS")
                return []
                
        except Exception as e:
            self.logger.error(f"Error recolectando datos NEO: {e}")
            return []
    
    async def _collect_small_bodies_data(self) -> List[Dict]:
        """
        Recupera datos de cuerpos pequeños del sistema solar de SBDB API.
        Nota: Esta API devuelve un objeto a la vez, así que consultamos varios conocidos.
        """
        self.logger.info("☄️ Conectando con JPL Small-Body Database...")
        
        try:
            # SBDB API requiere identificadores específicos - consultar algunos cuerpos conocidos
            known_bodies = [
                "Ceres", "Vesta", "Pallas", "Hygiea",  # Asteroides principales
                "1P/Halley", "2P/Encke", "4P/Faye"     # Cometas conocidos
            ]
            
            all_sbdb_data = []
            
            for body_name in known_bodies[:3]:  # Limitar a 3 para no sobrecargar
                try:
                    data = await self.nasa_client.make_request(
                        NASAEndpoint.SBDB,
                        {
                            "sstr": body_name,  # Búsqueda por nombre
                            "fields": "full_name,neo,pha,diameter,a,e,i"
                        }
                    )
                    
                    if data and 'data' in data:
                        transformed_data = self._transform_sbdb_data(data)
                        all_sbdb_data.extend(transformed_data)
                        
                except Exception as e:
                    self.logger.debug(f"Error consultando {body_name}: {e}")
                    continue
            
            self.metrics.data_sources['sbdb'] = len(all_sbdb_data)
            self.logger.info(f"☄️ Datos SBDB: {len(all_sbdb_data)} cuerpos pequeños")
            return all_sbdb_data
                
        except Exception as e:
            self.logger.warning(f"SBDB API no disponible: {e}")
            return []
    
    def _transform_exoplanet_data(self, raw_data: List[Dict]) -> List[Dict]:
        """
        Transforma y limpia datos brutos del Exoplanet Archive.
        Aplica conversiones de unidades, validaciones y enriquecimiento.
        Maneja valores None de forma segura.
        """
        transformed = []
        
        for planet in raw_data:
            try:
                # Validación básica de datos requeridos
                if not self._has_required_exoplanet_data(planet):
                    continue
                
                clean_planet = {
                    # Identificadores únicos
                    'name': planet.get('pl_name', '').strip(),
                    'catalog_id': f"NASA_EXO_{planet.get('pl_name', '').replace(' ', '_')}",
                    
                    # Propiedades planetarias fundamentales (con conversiones seguras)
                    'mass': self._safe_jupiter_to_earth_mass(planet.get('pl_bmassj')),
                    'radius': self._safe_jupiter_to_earth_radius(planet.get('pl_radj')),
                    'density': self._safe_float(planet.get('pl_dens')),
                    
                    # Propiedades orbitales
                    'orbital_period': self._safe_float(planet.get('pl_orbper')),
                    'eccentricity': self._safe_float(planet.get('pl_orbeccen')),
                    'inclination': self._safe_float(planet.get('pl_orbincl')),
                    
                    # Condiciones físicas
                    'equilibrium_temperature': self._safe_float(planet.get('pl_eqt')),
                    
                    # Propiedades estelares
                    'host_star_type': planet.get('st_spectype', 'Unknown').strip(),
                    'host_star_temperature': self._safe_float(planet.get('st_teff')),
                    'host_star_mass': self._safe_float(planet.get('st_mass')),
                    'host_star_radius': self._safe_float(planet.get('st_rad')),
                    
                    # Información de posición y distancia
                    'right_ascension': self._safe_float(planet.get('ra')),
                    'declination': self._safe_float(planet.get('dec')),
                    'distance_to_earth': self._safe_float(planet.get('sy_dist')),  # parsecs
                    
                    # Información de descubrimiento
                    'discovery_year': self._safe_int(planet.get('disc_year')),
                    'discovery_facility': planet.get('disc_facility', 'Unknown'),
                    'discovery_method': planet.get('discoverymethod', 'Unknown'),
                    
                    # Características de observación
                    'transit_depth': self._safe_float(planet.get('pl_trandep')),
                    'transit_midpoint': self._safe_float(planet.get('pl_tranmid')),
                    'radial_velocity_amplitude': self._safe_float(planet.get('pl_rvamp')),
                    
                    # Metadata del sistema
                    'data_source': 'NASA_Exoplanet_Archive',
                    'ingestion_timestamp': datetime.now().isoformat(),
                    'data_version': '1.0',
                    'data_quality_score': self._calculate_data_quality(planet)
                }
                
                # Validaciones adicionales de dominio
                if self._validate_planet_physics(clean_planet):
                    transformed.append(clean_planet)
                else:
                    self.logger.debug(f"Datos físicos inválidos para: {clean_planet['name']}")
                    
            except (ValueError, TypeError, KeyError) as e:
                self.logger.warning(f"Error transformando planeta {planet.get('pl_name')}: {e}")
                continue
        
        self.logger.info(f"Transformados {len(transformed)}/{len(raw_data)} exoplanetas válidos")
        return transformed
    
    def _transform_neo_data(self, neo_data: Dict) -> List[Dict]:
        """
        Transforma datos de objetos cercanos a la Tierra (NEOs) de NeoWS API.
        La estructura de datos es un diccionario por fecha con listas de NEOs.
        """
        transformed = []
        
        try:
            # neo_data es un diccionario donde las claves son fechas y los valores son listas de NEOs
            for date, neos in neo_data.items():
                for neo in neos:
                    try:
                        # Extraer datos básicos del NEO
                        neo_info = neo.get('neo_reference_id', '')
                        name = neo.get('name', f'NEO_{neo_info}').strip()
                        
                        # Datos orbitales y físicos
                        orbital_data = neo.get('orbital_data', {})
                        estimated_diameter = neo.get('estimated_diameter', {})
                        
                        clean_neo = {
                            # Identificadores
                            'name': name,
                            'catalog_id': f"NASA_NEO_{neo_info}",
                            
                            # Propiedades físicas
                            'diameter_min_km': self._safe_float(
                                estimated_diameter.get('kilometers', {}).get('estimated_diameter_min')
                            ),
                            'diameter_max_km': self._safe_float(
                                estimated_diameter.get('kilometers', {}).get('estimated_diameter_max')
                            ),
                            
                            # Propiedades orbitales
                            'orbital_period': self._safe_float(orbital_data.get('orbital_period')),
                            'perihelion_distance': self._safe_float(orbital_data.get('perihelion_distance')),
                            'aphelion_distance': self._safe_float(orbital_data.get('aphelion_distance')),
                            'eccentricity': self._safe_float(orbital_data.get('eccentricity')),
                            'inclination': self._safe_float(orbital_data.get('inclination')),
                            
                            # Clasificación de peligrosidad
                            'is_potentially_hazardous': neo.get('is_potentially_hazardous_asteroid', False),
                            'is_sentry_object': neo.get('is_sentry_object', False),
                            
                            # Información de aproximaciones cercanas
                            'close_approach_date': date,
                            
                            # Metadata
                            'data_source': 'NASA_NeoWS',
                            'ingestion_timestamp': datetime.now().isoformat(),
                            'data_version': '1.0'
                        }
                        
                        transformed.append(clean_neo)
                        
                    except Exception as e:
                        self.logger.warning(f"Error transformando NEO {neo.get('name')}: {e}")
                        continue
            
            self.logger.info(f"Transformados {len(transformed)} NEOs válidos")
            return transformed
            
        except Exception as e:
            self.logger.error(f"Error general transformando datos NEO: {e}")
            return []
    
    def _transform_sbdb_data(self, sbdb_data: Dict) -> List[Dict]:
        """
        Transforma datos de cuerpos pequeños del sistema solar de SBDB API.
        La estructura puede variar dependiendo de la consulta.
        """
        transformed = []
        
        try:
            # SBDB puede devolver datos en diferentes formatos
            # Si es una búsqueda por nombre, puede devolver un objeto único
            if 'data' in sbdb_data:
                data_rows = sbdb_data['data']
                if isinstance(data_rows, list) and len(data_rows) > 0:
                    # Formato: lista de listas
                    for row in data_rows:
                        if isinstance(row, list) and len(row) >= 4:
                            clean_sbdb = {
                                'name': row[0] or f'SBDB_{len(transformed)}',
                                'catalog_id': f"JPL_SBDB_{row[0].replace(' ', '_').replace('(', '').replace(')', '')}" if row[0] else f"JPL_SBDB_{len(transformed)}",
                                'diameter_km': self._safe_float(row[3]),
                                'is_neo': row[1] == 'Y' if len(row) > 1 else False,
                                'is_pha': row[2] == 'Y' if len(row) > 2 else False,
                                'data_source': 'JPL_Small_Body_Database',
                                'ingestion_timestamp': datetime.now().isoformat(),
                                'data_version': '1.0'
                            }
                            transformed.append(clean_sbdb)
                else:
                    self.logger.debug("SBDB data format unexpected")
            else:
                # Posible formato alternativo - objeto único
                self.logger.debug(f"SBDB response without 'data' key: {list(sbdb_data.keys())}")
            
            self.logger.info(f"Transformados {len(transformed)} cuerpos pequeños válidos")
            return transformed
            
        except Exception as e:
            self.logger.error(f"Error general transformando datos SBDB: {e}")
            return []
    
    def _has_required_exoplanet_data(self, planet_data: Dict) -> bool:
        """Valida que el planeta tenga datos mínimos requeridos"""
        required_fields = ['pl_name', 'pl_radj']
        return all(planet_data.get(field) is not None and planet_data.get(field) != '' for field in required_fields)
    
    def _validate_planet_physics(self, planet: Dict) -> bool:
        """Valida que los datos físicos del planeta sean razonables"""
        # Validar masa y radio positivos (si existen)
        mass = planet.get('mass')
        radius = planet.get('radius')
        
        if mass is not None and mass <= 0:
            return False
        if radius is not None and radius <= 0:
            return False
        
        # Validar rangos físicos razonables
        if mass is not None and mass > 10000:  # Masa muy alta para ser realista
            return False
            
        if radius is not None and radius > 30:   # Radio muy alto para ser realista
            return False
            
        # Validar temperatura de equilibrio razonable
        eq_temp = planet.get('equilibrium_temperature')
        if eq_temp is not None and eq_temp > 10000:  # Demasiado caliente
            return False
            
        return True
    
    def _calculate_data_quality(self, planet_data: Dict) -> float:
        """Calcula un score de calidad de datos para el planeta"""
        quality_score = 0.0
        total_fields = 0
        filled_fields = 0
        
        # Campos críticos para la calidad
        critical_fields = ['mass', 'radius', 'orbital_period', 'host_star_type']
        for field in critical_fields:
            total_fields += 1
            if planet_data.get(field) and planet_data[field] != 0:
                filled_fields += 1
        
        # Campos importantes
        important_fields = ['density', 'equilibrium_temperature', 'host_star_mass']
        for field in important_fields:
            total_fields += 1
            if planet_data.get(field) and planet_data[field] != 0:
                filled_fields += 1
        
        # Campos opcionales
        optional_fields = ['eccentricity', 'inclination', 'transit_depth']
        for field in optional_fields:
            total_fields += 1
            if planet_data.get(field) and planet_data[field] != 0:
                filled_fields += 0.5  # Peso menor para campos opcionales
        
        if total_fields > 0:
            quality_score = filled_fields / total_fields
        
        return round(quality_score, 2)
    
    def _safe_float(self, value: Any) -> Optional[float]:
        """Convierte valor a float de forma segura, retornando None si falla"""
        if value is None or value == '':
            return None
        try:
            result = float(value)
            return result if result > 0 else None  # Solo valores positivos
        except (ValueError, TypeError):
            return None
    
    def _safe_int(self, value: Any) -> Optional[int]:
        """Convierte valor a int de forma segura, retornando None si falla"""
        if value is None or value == '':
            return None
        try:
            result = int(float(value))  # Convertir primero a float por si es string
            return result if result > 0 else None
        except (ValueError, TypeError):
            return None
    
    def _safe_jupiter_to_earth_mass(self, jupiter_mass: Any) -> Optional[float]:
        """Convierte masa de Júpiter a masa terrestre de forma segura"""
        safe_mass = self._safe_float(jupiter_mass)
        if safe_mass is not None:
            return safe_mass * 317.8
        return None
    
    def _safe_jupiter_to_earth_radius(self, jupiter_radius: Any) -> Optional[float]:
        """Convierte radio de Júpiter a radio terrestre de forma segura"""
        safe_radius = self._safe_float(jupiter_radius)
        if safe_radius is not None:
            return safe_radius * 11.2
        return None
    
    def _jupiter_to_earth_mass(self, jupiter_mass: float) -> float:
        """Convierte masa de Júpiter a masa terrestre"""
        return jupiter_mass * 317.8 if jupiter_mass and jupiter_mass > 0 else 0.0
    
    def _jupiter_to_earth_radius(self, jupiter_radius: float) -> float:
        """Convierte radio de Júpiter a radio terrestre"""
        return jupiter_radius * 11.2 if jupiter_radius and jupiter_radius > 0 else 0.0
    
    def _get_incremental_update_date(self) -> Optional[datetime]:
        """Calcula la fecha para actualización incremental con margen de seguridad"""
        if self.state.last_successful_run:
            # Incluir margen de seguridad de 2 horas para cubrir posibles
            # actualizaciones retrasadas en la API de la NASA
            return self.state.last_successful_run - timedelta(hours=2)

        # Por defecto, obtener datos de la última semana
        return datetime.now() - timedelta(days=7)
    
    def _process_collection_results(self, results: List) -> List[Dict]:
        """
        Combina y valida datos de múltiples fuentes,
        eliminando duplicados y aplicando filtros finales.
        """
        all_data = []
        
        for result in results:
            if isinstance(result, Exception):
                self.logger.error(f"Error en fuente de datos: {result}")
                self.metrics.errors_encountered += 1
                continue
            
            if isinstance(result, list):
                all_data.extend(result)
        
        # Eliminar duplicados basados en catalog_id
        unique_planets = {}
        for planet in all_data:
            catalog_id = planet.get('catalog_id')
            if catalog_id and catalog_id not in unique_planets:
                unique_planets[catalog_id] = planet
        
        unique_planets_list = list(unique_planets.values())
        
        # Identificar planetas nuevos y actualizados
        new_planets = [
            p for p in unique_planets_list 
            if p['catalog_id'] not in self.state.processed_planet_ids
        ]
        
        self.metrics.new_planets = len(new_planets)
        self.metrics.updated_planets = len(unique_planets_list) - len(new_planets)
        
        # Actualizar conjunto de planetas procesados
        self.state.processed_planet_ids.update(
            p['catalog_id'] for p in unique_planets_list
        )
        
        self.logger.info(
            f"📈 Resumen recolección: {len(new_planets)} nuevos, "
            f"{self.metrics.updated_planets} actualizados, "
            f"{len(unique_planets_list)} totales"
        )
        
        return unique_planets_list