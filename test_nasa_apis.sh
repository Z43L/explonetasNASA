#!/bin/bash

# Script para probar las APIs de NASA con el entorno conda
# Uso: ./test_nasa_apis.sh

set -e

echo "🚀 Probando APIs de NASA con Exoplanet Archivist"
echo "================================================"

# Verificar que conda esté disponible
if ! command -v conda &> /dev/null; then
    echo "❌ Conda no está disponible. Ejecuta: ./init_conda.sh"
    exit 1
fi

# Activar entorno conda
echo "🐍 Activando entorno conda..."
source /Users/davidmoreno/miniconda/bin/activate
conda activate exo_env

echo "🧪 Probando APIs de NASA..."

# Ejecutar prueba de APIs
python -c "
import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from src.agents.data_collector import CosmicArchivist
    from src.agents.nasa_api_client import NASAAPIConfig, NASAEndpoint
    print('✅ Imports exitosos')
except ImportError as e:
    print(f'❌ Error de importación: {e}')
    sys.exit(1)

async def test_nasa_apis():
    print('🔧 Configurando cliente NASA...')
    config = NASAAPIConfig(
        base_urls={
            NASAEndpoint.EXOPLANET_ARCHIVE: 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync',
            NASAEndpoint.NEO_WSS: 'https://api.nasa.gov/neo/rest/v1',
            NASAEndpoint.SBDB: 'https://ssd-api.jpl.nasa.gov/sbdb.api'
        },
        api_key='DEMO_KEY'
    )

    archivist = CosmicArchivist(config)

    try:
        async with archivist.nasa_client:
            print('📡 Probando Exoplanet Archive...')
            planets = await archivist._collect_exoplanet_data()
            print(f'✅ Exoplanetas recolectados: {len(planets)}')

            print('🌍 Probando NeoWS API...')
            neos = await archivist._collect_near_earth_objects()
            print(f'✅ NEOs recolectados: {len(neos)}')

            print('☄️ Probando SBDB API...')
            sbdb = await archivist._collect_small_bodies_data()
            print(f'✅ Cuerpos pequeños recolectados: {len(sbdb)}')

            print('')
            print('🎉 ¡Todas las APIs funcionan correctamente!')
            print(f'📊 Total de objetos recolectados: {len(planets) + len(neos) + len(sbdb)}')

    except Exception as e:
        print(f'❌ Error durante las pruebas: {e}')
        import traceback
        traceback.print_exc()
        return False

    return True

success = asyncio.run(test_nasa_apis())
exit(0 if success else 1)
"

echo ""
echo "✅ Script completado"