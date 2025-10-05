"""
Plan de implementación detallado del sistema de base de datos vectorial de exoplanetas.
"""

IMPLEMENTATION_PLAN = {
    "fase_1": {
        "nombre": "Prototipo Mínimo Viable",
        "duracion_semanas": 4,
        "objetivos": [
            "Configuración del entorno de desarrollo",
            "Implementación básica de los 4 agentes",
            "Conexión con API de la NASA Exoplanet Archive",
            "Base de datos vectorial funcional",
            "Pipeline de procesamiento básico"
        ],
        "entregables": [
            "src/agents/ con implementaciones básicas",
            "Conexión funcional a ChromaDB",
            "Script de ingestión de datos inicial",
            "Búsqueda por similitud básica"
        ],
        "metricas_exito": [
            "Ingesta de ≥1000 exoplanetas",
            "Búsqueda por similitud funcional",
            "Pipeline automatizado ejecutable"
        ]
    },
    "fase_2": {
        "nombre": "Robustez y Escalabilidad", 
        "duracion_semanas": 3,
        "objetivos": [
            "Manejo robusto de errores",
            "Procesamiento incremental",
            "Sistema de logging y monitoreo",
            "Optimización de consultas"
        ],
        "dependencias": ["fase_1"]
    },
    "fase_3": {
        "nombre": "Análisis Avanzado",
        "duracion_semanas": 3,
        "objetivos": [
            "Implementación de clustering",
            "Detección de anomalías", 
            "Visualizaciones avanzadas",
            "API REST completa"
        ],
        "dependencias": ["fase_2"]
    }
}