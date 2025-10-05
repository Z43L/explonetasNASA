#!/bin/bash
echo "Iniciando ExoPlanet Explorer..."

# Iniciar backend
echo "Iniciando backend..."
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Esperar un momento para que el backend inicie
sleep 3

# Iniciar frontend
echo "Iniciando frontend..."
cd frontend && npm run dev &
FRONTEND_PID=$!

echo "Aplicación iniciada!"
echo "Frontend: http://localhost:5173"
echo "Backend: http://localhost:8000"
echo "Presiona Ctrl+C para detener"

# Función para limpiar procesos al salir
cleanup() {
    echo "Deteniendo servicios..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 0
}

# Capturar señal de interrupción
trap cleanup SIGINT SIGTERM

# Esperar
wait
