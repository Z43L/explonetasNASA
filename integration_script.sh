#!/bin/bash

# Script de Integración y Testing para Exoplanet Archivist
# Maneja configuración de git, testing de APIs y deployment

set -e

# Configurar colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Función para verificar si conda está disponible
check_conda() {
    if ! command -v conda &> /dev/null; then
        print_error "Conda no está disponible. Ejecuta: ./init_conda.sh"
        exit 1
    fi
}

# Función para activar entorno conda
activate_conda() {
    print_status "Activando entorno conda..."
    source /Users/davidmoreno/miniconda/bin/activate
    conda activate exo_env
    print_success "Entorno conda activado"
}

# Función para verificar archivos modificados
check_git_status() {
    print_status "Verificando estado de git..."

    # Verificar si hay cambios
    if [[ -n $(git status --porcelain) ]]; then
        print_warning "Hay cambios sin commitear:"
        git status --short

        echo
        read -p "¿Quieres agregar y commitear todos los cambios? (y/N): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            git add .
            echo
            read -p "Mensaje del commit: " commit_msg
            if [[ -z "$commit_msg" ]]; then
                commit_msg="Update $(date +%Y-%m-%d)"
            fi
            git commit -m "$commit_msg"
            print_success "Cambios commiteados"
        fi
    else
        print_status "No hay cambios pendientes"
    fi
}

# Función para hacer push
git_push() {
    print_status "Haciendo push a repositorio remoto..."

    # Verificar si hay commits para pushear
    if [[ -z $(git log --oneline origin/main..HEAD 2>/dev/null) ]]; then
        print_warning "No hay commits nuevos para pushear"
        return
    fi

    if git push --set-upstream origin main; then
        print_success "Push completado exitosamente"
    else
        print_error "Error en push. Verifica tu conexión y permisos"
        exit 1
    fi
}

# Función para testear APIs de NASA
test_nasa_apis() {
    print_status "Testeando APIs de NASA..."

    python -c "
import asyncio
import sys
sys.path.append('src')
from src.agents.data_collector import CosmicArchivist
from src.agents.nasa_api_client import NASAAPIConfig, NASAEndpoint

async def test():
    config = NASAAPIConfig(
        base_urls={
            NASAEndpoint.EXOPLANET_ARCHIVE: 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync',
            NASAEndpoint.NEO_WSS: 'https://api.nasa.gov/neo/rest/v1',
            NASAEndpoint.SBDB: 'https://ssd-api.jpl.nasa.gov/sbdb.api'
        },
        api_key='DEMO_KEY'
    )

    archivist = CosmicArchivist(config)
    results = {}

    try:
        async with archivist.nasa_client:
            print('🔭 Testing Exoplanet Archive...')
            planets = await archivist._collect_exoplanet_data()
            results['exoplanets'] = len(planets)
            print(f'   ✅ {len(planets)} exoplanets collected')

            print('🛰️  Testing NeoWS...')
            neos = await archivist._collect_near_earth_objects()
            results['neos'] = len(neos)
            print(f'   ✅ {len(neos)} NEOs collected')

            print('☄️  Testing SBDB...')
            sbdb = await archivist._collect_small_bodies_data()
            results['sbdb'] = len(sbdb)
            print(f'   ✅ {len(sbdb)} small bodies collected')

        print()
        print('📊 Results Summary:')
        print(f'   Exoplanets: {results[\"exoplanets\"]}')
        print(f'   NEOs: {results[\"neos\"]}')
        print(f'   Small Bodies: {results[\"sbdb\"]}')
        total = sum(results.values())
        print(f'   Total: {total} objects')

        if total > 0:
            print('🎉 All APIs working!')
            return True
        else:
            print('⚠️  Some APIs may have issues')
            return False

    except Exception as e:
        print(f'❌ Error: {e}')
        return False

success = asyncio.run(test())
exit(0 if success else 1)
"
}

# Función para ejecutar ingestion completa
run_ingestion() {
    print_status "Ejecutando ingestion completa..."

    if python ingest_periodic.py; then
        print_success "Ingestion completada exitosamente"
    else
        print_error "Error en ingestion"
        exit 1
    fi
}

# Función principal
main() {
    echo "🚀 Exoplanet Archivist Integration Script"
    echo "========================================"

    # Parsear argumentos
    case "${1:-}" in
        "test")
            check_conda
            activate_conda
            test_nasa_apis
            ;;
        "git")
            check_git_status
            git_push
            ;;
        "ingest")
            check_conda
            activate_conda
            run_ingestion
            ;;
        "all")
            check_conda
            activate_conda
            test_nasa_apis
            check_git_status
            git_push
            ;;
        *)
            echo "Uso: $0 {test|git|ingest|all}"
            echo
            echo "Comandos:"
            echo "  test   - Testea las APIs de NASA"
            echo "  git    - Maneja commits y push a git"
            echo "  ingest - Ejecuta ingestion completa"
            echo "  all    - Ejecuta todo el flujo completo"
            exit 1
            ;;
    esac
}

# Ejecutar función principal
main "$@"