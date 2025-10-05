import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import pandas as pd
from datetime import datetime
from src.agents.data_collector import CosmicArchivist, NASAAPIConfig, NASAEndpoint
from src.agents.nasa_api_client import NASAAPIClient

class TestCosmicArchivist:
    """Suite de pruebas para el Archivista Cósmico"""
    
    @pytest.fixture
    def mock_nasa_config(self):
        return NASAAPIConfig(
            base_urls={
                NASAEndpoint.EXOPLANET_ARCHIVE: "https://api.test.nasa.gov/exoplanet",
                NASAEndpoint.NEO_WSS: "https://api.test.nasa.gov/neows",
                NASAEndpoint.SBDB: "https://api.test.nasa.gov/sbdb"
            },
            api_key="test_key"
        )
    
    @pytest.fixture
    def sample_exoplanet_data(self):
        return [
            {
                'pl_name': 'Test Planet 1',
                'pl_bmassj': 1.0,
                'pl_radj': 1.0,
                'st_spectype': 'G2V'
            }
        ]
    
    @pytest.mark.asyncio
    async def test_data_collection_success(self, mock_nasa_config, sample_exoplanet_data):
        """Prueba recolección exitosa de datos"""
        with patch('src.agents.nasa_api_client.NASAAPIClient.make_request') as mock_request:
            mock_request.return_value = sample_exoplanet_data
            
            archivist = CosmicArchivist(mock_nasa_config)
            async with archivist.nasa_client:
                result, metrics = await archivist.collect_daily_updates()
            
            assert len(result) > 0
            assert metrics.planets_collected > 0
            assert metrics.errors_encountered == 0
    
    @pytest.mark.asyncio
    async def test_data_validation(self, mock_nasa_config):
        """Prueba validación de datos planetarios"""
        archivist = CosmicArchivist(mock_nasa_config)
        
        # Datos inválidos (masa negativa)
        invalid_planet = {
            'pl_name': 'Invalid Planet',
            'pl_bmassj': -1.0,  # Masa negativa
            'pl_radj': 1.0,
            'pl_orbper': 365.0
        }
        
        transformed = archivist._transform_exoplanet_data([invalid_planet])
        assert len(transformed) == 0  # Debe filtrar datos inválidos
    
    def test_jupiter_to_earth_conversion(self, mock_nasa_config):
        """Prueba conversión de unidades Júpiter-Tierra"""
        archivist = CosmicArchivist(mock_nasa_config)
        
        # Masa de Júpiter a Tierra
        earth_mass = archivist._jupiter_to_earth_mass(1.0)
        assert abs(earth_mass - 317.8) < 0.1
        
        # Radio de Júpiter a Tierra
        earth_radius = archivist._jupiter_to_earth_radius(1.0)
        assert abs(earth_radius - 11.2) < 0.1
    
    @pytest.mark.asyncio
    async def test_error_handling(self, mock_nasa_config):
        """Prueba manejo de errores en llamadas API"""
        with patch('src.agents.nasa_api_client.NASAAPIClient.make_request') as mock_request:
            mock_request.side_effect = Exception("API Error")
            
            archivist = CosmicArchivist(mock_nasa_config)
        async with archivist.nasa_client:
                result, metrics = await archivist.collect_daily_updates()
            
            assert metrics.errors_encountered > 0
            assert len(result) == 0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])