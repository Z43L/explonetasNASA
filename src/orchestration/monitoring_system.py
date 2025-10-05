from typing import Dict, List, Any
from dataclasses import dataclass
import time
import psutil
import logging
from datetime import datetime, timedelta
from prometheus_client import Counter, Histogram, Gauge, generate_latest

@dataclass
class SystemMetrics:
    """Métricas completas del sistema"""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    disk_usage: float
    active_agents: int
    total_queries: int
    successful_queries: int
    failed_queries: int
    average_response_time: float

class MonitoringSystem:
    """
    Sistema comprehensivo de monitorización y observabilidad
    para el ecosistema completo de agentes.
    """
    
    def __init__(self):
        # Métricas Prometheus
        self.queries_total = Counter('system_queries_total', 'Total de consultas del sistema')
        self.query_duration = Histogram('query_duration_seconds', 'Duración de consultas')
        self.active_agents_gauge = Gauge('active_agents', 'Agentes activos')
        self.system_health_gauge = Gauge('system_health_percentage', 'Salud del sistema en porcentaje')
        
        self.metrics_history: List[SystemMetrics] = []
        self.logger = logging.getLogger(__name__)
    
    def record_query(self, duration: float, success: bool = True):
        """Registra una consulta del sistema"""
        self.queries_total.inc()
        self.query_duration.observe(duration)
        
        if not success:
            failed_queries = Counter('failed_queries_total', 'Consultas fallidas')
            failed_queries.inc()
    
    def update_system_metrics(self):
        """Actualiza las métricas del sistema"""
        try:
            metrics = SystemMetrics(
                timestamp=datetime.now(),
                cpu_percent=psutil.cpu_percent(),
                memory_percent=psutil.virtual_memory().percent,
                disk_usage=psutil.disk_usage('/').percent,
                active_agents=self._count_active_agents(),
                total_queries=self.queries_total._value.get(),
                successful_queries=self.queries_total._value.get() - self._get_failed_queries(),
                failed_queries=self._get_failed_queries(),
                average_response_time=self.query_duration._sum.get() / max(1, self.query_duration._count.get())
            )
            
            self.metrics_history.append(metrics)
            self._clean_old_metrics()
            
            # Actualizar gauges de Prometheus
            self.active_agents_gauge.set(metrics.active_agents)
            self.system_health_gauge.set(self._calculate_system_health())
            
        except Exception as e:
            self.logger.error(f"Error actualizando métricas del sistema: {e}")
    
    def _count_active_agents(self) -> int:
        """Cuenta los agentes activos en el sistema"""
        # En una implementación real, esto consultaría el estado distribuido
        return len([m for m in self.metrics_history[-10:] 
                   if (datetime.now() - m.timestamp).total_seconds() < 60])
    
    def get_system_dashboard(self) -> Dict[str, Any]:
        """Genera datos para el dashboard del sistema"""
        if not self.metrics_history:
            return {}
        
        current_metrics = self.metrics_history[-1]
        
        return {
            "current_metrics": {
                "cpu_percent": current_metrics.cpu_percent,
                "memory_percent": current_metrics.memory_percent,
                "disk_usage": current_metrics.disk_usage,
                "active_agents": current_metrics.active_agents,
                "system_health": self._calculate_system_health()
            },
            "performance_metrics": {
                "queries_per_minute": self._calculate_qpm(),
                "average_response_time": current_metrics.average_response_time,
                "error_rate": self._calculate_error_rate()
            },
            "historical_trends": self._get_historical_trends()
        }
    
    def _calculate_system_health(self) -> float:
        """Calcula el porcentaje de salud del sistema"""
        if not self.metrics_history:
            return 0.0
        
        current = self.metrics_history[-1]
        
        # Factores de salud (todos entre 0 y 1)
        cpu_health = max(0, 1 - current.cpu_percent / 100)
        memory_health = max(0, 1 - current.memory_percent / 100)
        disk_health = max(0, 1 - current.disk_usage / 100)
        query_success_rate = current.successful_queries / max(1, current.total_queries)
        
        # Promedio ponderado
        health_score = (
            cpu_health * 0.25 +
            memory_health * 0.25 +
            disk_health * 0.20 +
            query_success_rate * 0.30
        )
        
        return health_score * 100  # Convertir a porcentaje