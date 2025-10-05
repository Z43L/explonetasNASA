from typing import Dict, List, Any, Callable, Optional
from dataclasses import dataclass
from enum import Enum
import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor

class EventType(Enum):
    """Tipos de eventos en el sistema"""
    DATA_UPDATE_AVAILABLE = "data_update_available"
    VECTOR_DB_UPDATED = "vector_db_updated"
    SIMILARITY_ANALYSIS_COMPLETE = "similarity_analysis_complete"
    ANOMALY_DETECTED = "anomaly_detected"
    USER_QUERY_RECEIVED = "user_query_received"
    SYSTEM_ERROR = "system_error"

@dataclass
class SystemEvent:
    """Evento del sistema para comunicación entre componentes"""
    event_type: EventType
    source: str
    timestamp: float
    data: Dict[str, Any]
    correlation_id: Optional[str] = None

class EventBus:
    """
    Bus de eventos para comunicación desacoplada entre componentes del sistema.
    Implementa el patrón publisher-subscriber para orquestación flexible.
    """
    
    def __init__(self):
        self.subscribers: Dict[EventType, List[Callable]] = {}
        self.logger = logging.getLogger(__name__)
        self.executor = ThreadPoolExecutor(max_workers=10)
    
    def subscribe(self, event_type: EventType, callback: Callable):
        """Suscribe un callback a un tipo de evento específico"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)
        self.logger.debug(f"Callback suscrito a evento: {event_type}")
    
    async def publish(self, event: SystemEvent):
        """Publica un evento a todos los suscriptores"""
        if event.event_type not in self.subscribers:
            return
        
        self.logger.info(f"Publicando evento: {event.event_type} desde {event.source}")
        
        # Ejecutar callbacks de manera asíncrona
        callbacks = self.subscribers[event.event_type]
        tasks = [self._execute_callback(callback, event) for callback in callbacks]
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def _execute_callback(self, callback: Callable, event: SystemEvent):
        """Ejecuta un callback de manera segura"""
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(event)
            else:
                await asyncio.get_event_loop().run_in_executor(
                    self.executor, callback, event
                )
        except Exception as e:
            self.logger.error(f"Error ejecutando callback para evento {event.event_type}: {e}")