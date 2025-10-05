import time
import psutil
from typing import Dict, Any, List
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

@dataclass
class DatabaseHealth:
    """Estado de salud de la base de datos vectorial"""
    status: str  # "healthy", "degraded", "unhealthy"
    collection_size: int
    index_size_mb: float
    query_performance: float  # consultas por segundo
    memory_usage_mb: float
    last_backup: datetime
    error_rate: float

class DatabaseHealthMonitor:
    """
    Monitor de salud y rendimiento para la base de datos vectorial.
    """
    
    def __init__(self, vector_db: 'ExoplanetVectorDatabase'):
        self.vector_db = vector_db
        self.logger = logging.getLogger(__name__)
        self.performance_history: List[Dict] = []
    
    def check_health(self) -> DatabaseHealth:
        """
        Realiza una verificación completa de salud de la base de datos.
        """
        try:
            # Obtener información básica de la colección
            collection_info = self.vector_db.collection.get()
            collection_size = len(collection_info["ids"]) if collection_info["ids"] else 0
            
            # Calcular uso de memoria
            process = psutil.Process()
            memory_usage = process.memory_info().rss / 1024 / 1024  # MB
            
            # Métricas de rendimiento
            query_performance = self._calculate_query_performance()
            error_rate = self._calculate_error_rate()
            
            # Estado del índice
            index_size = self._estimate_index_size(collection_size)
            
            # Determinar estado general
            status = self._determine_health_status(
                collection_size, memory_usage, error_rate
            )
            
            health = DatabaseHealth(
                status=status,
                collection_size=collection_size,
                index_size_mb=index_size,
                query_performance=query_performance,
                memory_usage_mb=memory_usage,
                last_backup=self._get_last_backup_time(),
                error_rate=error_rate
            )
            
            # Registrar en historial
            self.performance_history.append({
                "timestamp": datetime.now(),
                "health": health
            })
            
            # Mantener solo últimas 1000 entradas
            if len(self.performance_history) > 1000:
                self.performance_history = self.performance_history[-1000:]
            
            return health
            
        except Exception as e:
            self.logger.error(f"Error verificando salud de la base de datos: {e}")
            return DatabaseHealth(
                status="unhealthy",
                collection_size=0,
                index_size_mb=0,
                query_performance=0,
                memory_usage_mb=0,
                last_backup=datetime.now(),
                error_rate=1.0
            )
    
    def _calculate_query_performance(self) -> float:
        """Calcula el rendimiento actual de consultas (QPS)"""
        # Analizar historial reciente de rendimiento
        recent_performance = [
            p for p in self.performance_history
            if p["timestamp"] > datetime.now() - timedelta(minutes=5)
        ]
        
        if not recent_performance:
            return 0.0
        
        # Calcular consultas por segundo promedio
        total_queries = sum(
            p["health"].query_performance for p in recent_performance
        )
        return total_queries / len(recent_performance)
    
    def generate_health_report(self) -> Dict[str, Any]:
        """Genera un reporte completo de salud"""
        health = self.check_health()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": health.status,
            "metrics": {
                "collection_size": health.collection_size,
                "index_size_mb": round(health.index_size_mb, 2),
                "query_performance": round(health.query_performance, 2),
                "memory_usage_mb": round(health.memory_usage_mb, 2),
                "error_rate": round(health.error_rate, 4)
            },
            "recommendations": self._generate_recommendations(health)
        }
        
        return report
    
    def _generate_recommendations(self, health: DatabaseHealth) -> List[str]:
        """Genera recomendaciones basadas en el estado de salud"""
        recommendations = []
        
        if health.collection_size > 100000:
            recommendations.append(
                "Considerar sharding para colecciones grandes"
            )
        
        if health.memory_usage_mb > 1000:
            recommendations.append(
                "Optimizar uso de memoria o escalar recursos"
            )
        
        if health.error_rate > 0.01:
            recommendations.append(
                "Investigar causas de errores en consultas"
            )
        
        if health.query_performance < 10:
            recommendations.append(
                "Revisar configuración de índices para mejorar rendimiento"
            )
        
        return recommendations