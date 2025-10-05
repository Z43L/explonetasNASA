#!/bin/bash

# Script para configurar la ingesta periódica automática
# Configura un cron job para ejecutar la ingesta diaria

echo "⏰ Configurando ingesta periódica automática..."

# Verificar si cron está disponible
if ! command -v crontab &> /dev/null; then
    echo "❌ Cron no está disponible en este sistema."
    echo "🔄 En macOS, puedes usar launchd o ejecutar manualmente."
    exit 1
fi

# Directorio del proyecto
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPT_PATH="$PROJECT_DIR/ingest_periodic.sh"

# Crear script wrapper para cron
cat > "$SCRIPT_PATH" << 'EOF'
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
EOF

chmod +x "$SCRIPT_PATH"

# Configurar cron job para ejecutar diariamente a las 2 AM
CRON_JOB="0 2 * * * $SCRIPT_PATH"

# Verificar si el job ya existe
if crontab -l | grep -q "$SCRIPT_PATH"; then
    echo "⚠️ El cron job ya existe. Actualizando..."
    # Remover job existente
    crontab -l | grep -v "$SCRIPT_PATH" | crontab -
fi

# Agregar nuevo job
(crontab -l ; echo "$CRON_JOB") | crontab -

echo "✅ Cron job configurado para ejecutar diariamente a las 2:00 AM"
echo "📋 Para ver jobs activos: crontab -l"
echo "🗑️ Para remover: crontab -r"
echo "📄 Logs disponibles en: ingest_periodic.log"

# Probar ejecución inmediata (opcional)
read -p "¿Quieres probar la ejecución ahora? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🧪 Probando ejecución..."
    bash "$SCRIPT_PATH"
fi