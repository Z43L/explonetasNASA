#!/bin/bash
# Wrapper script para ingesta periódica - ejecutado por cron

# Cambiar al directorio del proyecto
cd /Users/davidmoreno/Downloads/exo

# Activar entorno conda
source $HOME/miniconda/etc/profile.d/conda.sh
conda activate exo_env

# Ejecutar ingesta periódica
echo "$(date): Ejecutando ingesta periódica" >> ingest_periodic.log
python ingest_periodic.py >> ingest_periodic.log 2>&1

echo "$(date): Ingesta completada" >> ingest_periodic.log
