#!/usr/bin/env python3
"""
Cliente unificado para APIs de la NASA - Exoplanet Archive, Small-Body Database, etc.
"""

import requests
import json
import time
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NASAExoplanetAPI:
    """Cliente para NASA Exoplanet Archive API"""

    def __init__(self):
        self.base_url = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
        self.last_update = None

    def get_exoplanet_updates(self, since_date: Optional[str] = None) -> List[Dict[str, Any]]:
        """Obtiene actualizaciones de exoplanetas desde la fecha especificada"""
        try:
            # Usar tabla pscomppars para datos completos
            query = """
            SELECT pl_name, hostname, pl_bmasse, pl_rade, pl_orbper, pl_eqt,
                   gaia_dist, pl_habitable, pl_disc, pl_discmethod
            FROM pscomppars
            """

            if since_date:
                query += f" WHERE pl_disc > '{since_date}'"

            query += " ORDER BY pl_disc DESC"

            params = {
                'query': query.strip(),
                'format': 'json'
            }

            logger.info(f"Consultando exoplanetas desde {since_date or 'inicio'}")
            response = requests.get(self.base_url, params=params, timeout=60)
            response.raise_for_status()

            data = response.json()
            logger.info(f"Obtenidos {len(data)} exoplanetas")

            # Procesar y limpiar datos
            processed_data = []
            for planet in data:
                try:
                    processed_planet = {
                        'name': planet.get('pl_name', '').strip(),
                        'star': planet.get('hostname', '').strip(),
                        'mass': float(planet.get('pl_bmasse', 0) or 0),
                        'radius': float(planet.get('pl_rade', 0) or 0),
                        'period': float(planet.get('pl_orbper', 0) or 0),
                        'temperature': float(planet.get('pl_eqt', 0) or 0),
                        'distance': float(planet.get('gaia_dist', 0) or 0),
                        'habitable': planet.get('pl_habitable', '0') == '1',
                        'discovery_date': planet.get('pl_disc', ''),
                        'discovery_method': planet.get('pl_discmethod', ''),
                        'object_type': 'exoplanet',
                        'data_source': 'NASA Exoplanet Archive',
                        'last_updated': datetime.now().isoformat()
                    }

                    # Solo incluir planetas con datos básicos
                    if (processed_planet['name'] and processed_planet['star'] and
                        processed_planet['mass'] > 0 and processed_planet['distance'] > 0):
                        processed_data.append(processed_planet)

                except (ValueError, KeyError) as e:
                    logger.warning(f"Error procesando exoplaneta {planet.get('pl_name', 'Unknown')}: {e}")
                    continue

            return processed_data[:500]  # Limitar para evitar sobrecarga

        except Exception as e:
            logger.error(f"Error obteniendo exoplanetas: {e}")
            return []

class NASASmallBodyAPI:
    """Cliente para NASA Small-Body Database API"""

    def __init__(self):
        self.base_url = "https://ssd-api.jpl.nasa.gov"

    def get_comets(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Obtiene datos de cometas"""
        try:
            # Buscar cometas con datos orbitales
            url = f"{self.base_url}/sbdb.api"
            params = {
                'fields': 'full_name,diameter,a,e,i,q,ad,per,ma,epoch',
                'full-prec': 'true',
                'limit': limit
            }

            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()

            comets = []
            if 'data' in data:
                for item in data['data']:
                    try:
                        comet = {
                            'name': item[0] if len(item) > 0 else 'Unknown Comet',
                            'diameter': float(item[1]) if len(item) > 1 and item[1] else None,
                            'semi_major_axis': float(item[2]) if len(item) > 2 and item[2] else None,
                            'eccentricity': float(item[3]) if len(item) > 3 and item[3] else None,
                            'inclination': float(item[4]) if len(item) > 4 and item[4] else None,
                            'perihelion_distance': float(item[5]) if len(item) > 5 and item[5] else None,
                            'aphelion_distance': float(item[6]) if len(item) > 6 and item[6] else None,
                            'period': float(item[7]) if len(item) > 7 and item[7] else None,
                            'object_type': 'comet',
                            'data_source': 'NASA Small-Body Database',
                            'last_updated': datetime.now().isoformat()
                        }
                        comets.append(comet)
                    except (ValueError, IndexError) as e:
                        logger.warning(f"Error procesando cometa: {e}")
                        continue

            logger.info(f"Obtenidos {len(comets)} cometas")
            return comets

        except Exception as e:
            logger.error(f"Error obteniendo cometas: {e}")
            return []

    def get_asteroids(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Obtiene datos de asteroides"""
        try:
            # Para asteroides usamos una consulta diferente
            url = f"{self.base_url}/sbdb.api"
            params = {
                'fields': 'full_name,diameter,a,e,i,H,class',
                'full-prec': 'true',
                'limit': limit
            }

            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()

            asteroids = []
            if 'data' in data:
                for item in data['data']:
                    try:
                        # Filtrar para obtener principalmente asteroides (no cometas)
                        name = item[0] if len(item) > 0 else 'Unknown Asteroid'
                        if '(' in name and ')' in name:  # Es un asteroide numerado
                            asteroid = {
                                'name': name,
                                'diameter': float(item[1]) if len(item) > 1 and item[1] else None,
                                'semi_major_axis': float(item[2]) if len(item) > 2 and item[2] else None,
                                'eccentricity': float(item[3]) if len(item) > 3 and item[3] else None,
                                'inclination': float(item[4]) if len(item) > 4 and item[4] else None,
                                'magnitude': float(item[5]) if len(item) > 5 and item[5] else None,
                                'classification': item[6] if len(item) > 6 else None,
                                'object_type': 'asteroid',
                                'data_source': 'NASA Small-Body Database',
                                'last_updated': datetime.now().isoformat()
                            }
                            asteroids.append(asteroid)
                    except (ValueError, IndexError) as e:
                        continue

            logger.info(f"Obtenidos {len(asteroids)} asteroides")
            return asteroids

        except Exception as e:
            logger.error(f"Error obteniendo asteroides: {e}")
            return []

class NASAMeteoriteAPI:
    """Cliente para NASA Meteorite Landings API"""

    def __init__(self):
        self.base_url = "https://data.nasa.gov/resource"

    def get_meteorites(self, limit: int = 200) -> List[Dict[str, Any]]:
        """Obtiene datos de meteoritos"""
        try:
            url = f"{self.base_url}/y77d-th95.json"
            params = {
                '$limit': limit,
                '$order': 'year DESC'
            }

            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()

            meteorites = []
            for item in data:
                try:
                    meteorite = {
                        'name': item.get('name', 'Unknown'),
                        'mass': float(item.get('mass_g', 0)) / 1000 if item.get('mass_g') else None,  # kg
                        'classification': item.get('recclass', 'Unknown'),
                        'location': f"{item.get('reclat', '')}, {item.get('reclong', '')}" if item.get('reclat') and item.get('reclong') else None,
                        'year': item.get('year', '').split('-')[0] if item.get('year') else None,
                        'fall_type': item.get('fall', 'Unknown'),
                        'object_type': 'meteorite',
                        'data_source': 'NASA Meteorite Landings',
                        'last_updated': datetime.now().isoformat()
                    }
                    meteorites.append(meteorite)
                except (ValueError, KeyError) as e:
                    continue

            logger.info(f"Obtenidos {len(meteorites)} meteoritos")
            return meteorites

        except Exception as e:
            logger.error(f"Error obteniendo meteoritos: {e}")
            return []

class NASAAPIClient:
    """Cliente unificado para todas las APIs de la NASA"""

    def __init__(self):
        self.exoplanet_api = NASAExoplanetAPI()
        self.small_body_api = NASASmallBodyAPI()
        self.meteorite_api = NASAMeteoriteAPI()

    def get_all_celestial_objects(self, since_date: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """Obtiene todos los tipos de objetos celestes disponibles"""
        logger.info("🚀 Iniciando recolección masiva de datos de la NASA...")

        results = {
            'exoplanets': self.exoplanet_api.get_exoplanet_updates(since_date),
            'comets': self.small_body_api.get_comets(),
            'asteroids': self.small_body_api.get_asteroids(),
            'meteorites': self.meteorite_api.get_meteorites()
        }

        total_objects = sum(len(objects) for objects in results.values())
        logger.info(f"✅ Recolección completada. Total objetos: {total_objects}")

        return results

    def get_recent_discoveries(self, days: int = 30) -> List[Dict[str, Any]]:
        """Obtiene descubrimientos recientes"""
        since_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        return self.exoplanet_api.get_exoplanet_updates(since_date)