#!/usr/bin/env python3
"""
Script de prueba para el sistema de recolección de datos de exoplanetas
Prueba todas las APIs de la NASA: Exoplanet Archive, NeoWS y SBDB
"""

import asyncio
import sys
import os
from pathlib import Path

# Agregar el directorio src al path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.agents.data_collector import CosmicArchivist
from src.agents.nasa_api_client import NASAAPIConfig, NASAEndpoint
from src.config.nasa_config import NASAAPIConfig as ConfigNASA

def setup_nasa_config():
    """Configura la conexión con las APIs de la NASA"""
    # Usar configuración desde el archivo de configuración
    nasa_config = ConfigNASA()

    return NASAAPIConfig(
        base_urls={
            NASAEndpoint.EXOPLANET_ARCHIVE: nasa_config.exoplanet_archive_base_url,
            NASAEndpoint.NEO_WSS: nasa_config.neows_base_url,
            NASAEndpoint.SBDB: nasa_config.sbdb_base_url
        },
        api_key=nasa_config.api_key,
        rate_limit_per_hour=1000,
        timeout_seconds=30
    )

async def test_individual_apis():
    """Prueba cada API individualmente"""
    print("🚀 Probando APIs de la NASA individualmente...")

    config = setup_nasa_config()
    archivist = CosmicArchivist(config)

    try:
        async with archivist.nasa_client:
            print("\n" + "="*50)
            print("📡 Probando NASA Exoplanet Archive...")
            print("="*50)

            planets = await archivist._collect_exoplanet_data()
            print(f"✅ Exoplanetas recolectados: {len(planets)}")
            if planets:
                print(f"📊 Ejemplo: {planets[0]['name']} (Masa: {planets[0].get('mass', 'N/A')} masas terrestres)")

            print("\n" + "="*50)
            print("🌍 Probando NASA NeoWS API...")
            print("="*50)

            neos = await archivist._collect_near_earth_objects()
            print(f"✅ Objetos NEO recolectados: {len(neos)}")
            if neos:
                print(f"📊 Ejemplo: {neos[0]['name']} (Diámetro: {neos[0].get('diameter_min_km', 'N/A')}-{neos[0].get('diameter_max_km', 'N/A')} km)")

            print("\n" + "="*50)
            print("☄️ Probando JPL Small-Body Database...")
            print("="*50)

            sbdb = await archivist._collect_small_bodies_data()
            print(f"✅ Cuerpos pequeños recolectados: {len(sbdb)}")
            if sbdb:
                print(f"📊 Ejemplo: {sbdb[0]['name']} (Diámetro: {sbdb[0].get('diameter_km', 'N/A')} km)")
            else:
                print("⚠️ SBDB no devolvió datos (API restrictiva)")

    except Exception as e:
        print(f"❌ Error en pruebas individuales: {e}")
        import traceback
        traceback.print_exc()

async def test_complete_system():
    """Prueba el sistema completo de recolección diaria"""
    print("\n" + "="*60)
    print("🌟 Probando sistema completo de recolección diaria...")
    print("="*60)

    config = setup_nasa_config()
    archivist = CosmicArchivist(config)

    try:
        # Ejecutar recolección completa
        all_data, metrics = await archivist.collect_daily_updates()

        print("✅ Recolección completada exitosamente!"        print(f"📊 Total de objetos recolectados: {len(all_data)}")
        print(f"⏱️ Tiempo de ejecución: {metrics.collection_duration:.2f} segundos")
        print(f"📈 Nuevos objetos: {metrics.new_planets}")
        print(f"🔄 Objetos actualizados: {metrics.updated_planets}")
        print(f"📊 Fuentes de datos: {metrics.data_sources}")

        # Mostrar resumen por fuente
        print("\n📋 Resumen por fuente:")
        for source, count in metrics.data_sources.items():
            print(f"  • {source}: {count} objetos")

        # Mostrar algunos ejemplos
        if all_data:
            print("
🔍 Ejemplos de datos recolectados:"            for i, obj in enumerate(all_data[:3]):
                print(f"  {i+1}. {obj.get('name', 'Unknown')} ({obj.get('data_source', 'Unknown')})")

    except Exception as e:
        print(f"❌ Error en sistema completo: {e}")
        import traceback
        traceback.print_exc()

async def main():
    """Función principal"""
    print("🪐 Exoplanet Archivist - Prueba de APIs de la NASA")
    print("="*55)

    # Verificar que estamos en el directorio correcto
    if not Path('src').exists():
        print("❌ Error: Ejecuta este script desde el directorio raíz del proyecto")
        sys.exit(1)

    # Probar APIs individuales
    await test_individual_apis()

    # Probar sistema completo
    await test_complete_system()

    print("\n" + "="*55)
    print("🎉 Pruebas completadas!")
    print("="*55)

if __name__ == "__main__":
    # Verificar que conda esté disponible
    try:
        import subprocess
        result = subprocess.run(['conda', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print("⚠️ Conda no está disponible. Asegúrate de activar el entorno conda:")
            print("   source ~/miniconda/bin/activate && conda activate exo_env")
    except:
        pass

    # Ejecutar pruebas
    asyncio.run(main())