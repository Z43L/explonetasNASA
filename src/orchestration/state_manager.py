from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import json
import redis
import logging
from datetime import datetime

class SystemState(Enum):
    INITIALIZING = "initializing"
    READY = "ready"
    PROCESSING = "processing"
    MAINTENANCE = "maintenance"
    ERROR = "error"

@dataclass
class AgentState:
    """Estado de un agente individual"""
    agent_name: str
    status: str
    last_heartbeat: datetime
    current_operation: Optional[str] = None
    metrics: Dict[str, Any] = field(default_factory=dict)

class DistributedStateManager:
    """
    Gestor de estado distribuido para coordinar múltiples instancias
    y asegurar consistencia en el sistema.
    """
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_client = redis.Redis.from_url(redis_url)
        self.agent_states: Dict[str, AgentState] = {}
        self.system_state = SystemState.INITIALIZING
        self.logger = logging.getLogger(__name__)
    
    def update_agent_state(self, agent_name: str, status: str, operation: str = None):
        """Actualiza el estado de un agente específico"""
        agent_state = AgentState(
            agent_name=agent_name,
            status=status,
            last_heartbeat=datetime.now(),
            current_operation=operation
        )
        
        self.agent_states[agent_name] = agent_state
        
        # Persistir en Redis para acceso distribuido
        state_key = f"agent_state:{agent_name}"
        self.redis_client.setex(
            state_key,
            60,  # TTL de 60 segundos
            json.dumps({
                "status": status,
                "last_heartbeat": agent_state.last_heartbeat.isoformat(),
                "current_operation": operation
            })
        )
    
    def get_system_health(self) -> Dict[str, Any]:
        """Obtiene el estado de salud completo del sistema"""
        now = datetime.now()
        healthy_agents = []
        unhealthy_agents = []
        
        for agent_name, state in self.agent_states.items():
            time_since_heartbeat = (now - state.last_heartbeat).total_seconds()
            
            agent_health = {
                "name": agent_name,
                "status": state.status,
                "current_operation": state.current_operation,
                "seconds_since_heartbeat": time_since_heartbeat,
                "healthy": time_since_heartbeat < 30  # 30 segundos de tolerancia
            }
            
            if agent_health["healthy"]:
                healthy_agents.append(agent_health)
            else:
                unhealthy_agents.append(agent_health)
        
        return {
            "system_state": self.system_state.value,
            "timestamp": now.isoformat(),
            "healthy_agents": healthy_agents,
            "unhealthy_agents": unhealthy_agents,
            "total_agents": len(self.agent_states),
            "health_percentage": len(healthy_agents) / len(self.agent_states) * 100 if self.agent_states else 0
        }
    
    def acquire_lock(self, lock_name: str, ttl: int = 30) -> bool:
        """Adquiere un lock distribuido"""
        try:
            return bool(self.redis_client.set(lock_name, "locked", nx=True, ex=ttl))
        except Exception as e:
            self.logger.error(f"Error adquiriendo lock {lock_name}: {e}")
            return False
    
    def release_lock(self, lock_name: str):
        """Libera un lock distribuido"""
        try:
            self.redis_client.delete(lock_name)
        except Exception as e:
            self.logger.error(f"Error liberando lock {lock_name}: {e}")