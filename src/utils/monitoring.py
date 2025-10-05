import logging
import time
import json
import asyncio
from functools import wraps
from typing import Dict, Any, Optional
from datetime import datetime
import prometheus_client
from prometheus_client import Counter, Histogram, Gauge, generate_latest
from dataclasses import dataclass, asdict

@dataclass
class AgentMetrics:
    """Métricas específicas para cada agente"""
    requests_total: int = 0
    requests_failed: int = 0
    average_response_time: float = 0.0
    last_execution: Optional[datetime] = None

class MonitoringSystem:
    """
    Sistema completo de monitoreo para todos los agentes y componentes.
    """
    
    def __init__(self):
        # Métricas Prometheus
        self.agent_requests = Counter(
            'agent_requests_total', 
            'Total de solicitudes por agente', 
            ['agent_name', 'status']
        )
        
        self.request_duration = Histogram(
            'request_duration_seconds',
            'Duración de las solicitudes',
            ['agent_name', 'operation']
        )
        
        self.database_size = Gauge(
            'database_planets_total',
            'Número total de planetas en la base de datos'
        )
        
        # Métricas personalizadas por agente
        self.agent_metrics: Dict[str, AgentMetrics] = {}
        
        # Configurar logging
        self._setup_logging()
    
    def _setup_logging(self):
        """Configura el sistema de logging estructurado"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/system.log'),
                logging.StreamHandler()
            ]
        )
    
    def monitor_agent(self, agent_name: str):
        """Decorator para monitorear métricas de agentes"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                start_time = time.time()
                
                # Inicializar métricas si es necesario
                if agent_name not in self.agent_metrics:
                    self.agent_metrics[agent_name] = AgentMetrics()

                try:
                    # Ejecutar la función (puede ser sync o async)
                    if asyncio.iscoroutinefunction(func):
                        result = await func(*args, **kwargs)
                    else:
                        # Para funciones sync, ejecutar en thread pool
                        import concurrent.futures
                        loop = asyncio.get_event_loop()
                        result = await loop.run_in_executor(None, func, *args, **kwargs)
                    
                    duration = time.time() - start_time
                    
                    # Actualizar métricas
                    self.agent_metrics[agent_name].requests_total += 1
                    self.agent_metrics[agent_name].average_response_time = (
                        (self.agent_metrics[agent_name].average_response_time * 
                         (self.agent_metrics[agent_name].requests_total - 1) + duration) /
                        self.agent_metrics[agent_name].requests_total
                    )
                    self.agent_metrics[agent_name].last_execution = datetime.now()
                    
                    # Métricas Prometheus
                    self.agent_requests.labels(
                        agent_name=agent_name, 
                        status='success'
                    ).inc()
                    self.request_duration.labels(
                        agent_name=agent_name,
                        operation=func.__name__
                    ).observe(duration)
                    
                    return result
                    
                except Exception as e:
                    self.agent_metrics[agent_name].requests_failed += 1
                    self.agent_requests.labels(
                        agent_name=agent_name, 
                        status='error'
                    ).inc()
                    logging.error(f"Error en agente {agent_name}.{func.__name__}: {e}")
                    raise

            return wrapper
        return decorator
    
    def get_system_metrics(self) -> Dict[str, Any]:
        """Obtiene métricas completas del sistema"""
        return {
            'agent_metrics': {
                name: asdict(metrics) 
                for name, metrics in self.agent_metrics.items()
            },
            'prometheus_metrics': generate_latest().decode('utf-8'),
            'system_status': self._get_system_status()
        }
    
    def _get_system_status(self) -> Dict[str, Any]:
        """Obtiene el estado general del sistema"""
        total_requests = sum(
            m.requests_total for m in self.agent_metrics.values()
        )
        total_errors = sum(
            m.requests_failed for m in self.agent_metrics.values()
        )
        
        return {
            'total_requests': total_requests,
            'total_errors': total_errors,
            'error_rate': total_errors / total_requests if total_requests > 0 else 0,
            'uptime': self._get_system_uptime(),
            'agents_online': list(self.agent_metrics.keys())
        }

    def _get_system_uptime(self) -> float:
        """Calcula el tiempo de funcionamiento del sistema"""
        # Implementación básica - debería ser mejorada
        return time.time()

# Instancia global del sistema de monitoreo
monitoring_system = MonitoringSystem()

# Decorator de conveniencia
def monitor_agent(agent_name: str):
    return monitoring_system.monitor_agent(agent_name)