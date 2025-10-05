
import schedule

import time

from nasa_api_client import NASAExoplanetAPI



class CosmicArchivist:

    def __init__(self):

        self.nasa_api = NASAExoplanetAPI()

        self.update_interval = 24 * 60 * 60  # 24 horas en segundos

    

    def collect_daily_data(self):

        """Recolecta datos diarios de las APIs de la NASA"""

        try:

            exoplanet_data = self.nasa_api.get_exoplanet_updates()

        near_earth_objects = self.nasa_api.get_neo_updates()

        small_bodies = self.nasa_api.get_sbdb_updates()

            

            return self._merge_data_sources(

                exoplanet_data, near_earth_objects, small_bodies

            )

        except Exception as e:

            print(f"Error en recolección de datos: {e}")

            return None
