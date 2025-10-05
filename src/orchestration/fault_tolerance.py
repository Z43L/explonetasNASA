from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass
import asyncio
import logging
from datetime import datetime, timedelta

@dataclass
class CircuitBreakerState:
    """Estado del circuit breaker"""
    failures: int = 0
    last_failure: Optional[datetime] = None
    state: str = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    next_check: Optional[datetime] = None

class CircuitBreaker:
    """
    Implementación de circuit breaker para prevenir fallos en cascada
    en llamadas a servicios externos.
    """
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.state = CircuitBreakerState()
        self.logger = logging.getLogger(__name__)
    
    async def execute(self, func: Callable, *args, **kwargs) -> Any:
        """Ejecuta una función protegida por el circuit breaker"""
        if self.state.state == "OPEN":
            if self.state.next_check and datetime.now() < self.state.next_check:
                raise CircuitBreakerOpenError("Circuit breaker is OPEN")
            else:
                self.state.state = "HALF_OPEN"
        
        try:
            result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
            
            # Reiniciar en éxito
            if self.state.state == "HALF_OPEN":
                self.state = CircuitBreakerState()  # Volver a CLOSED
            
            return result
            
        except Exception as e:
            self._record_failure()
            raise
    
    def _record_failure(self):
        """Registra un fallo y actualiza el estado"""
        self.state.failures += 1
        self.state.last_failure = datetime.now()
        
        if self.state.failures >= self.failure_threshold:
            self.state.state = "OPEN"
            self.state.next_check = datetime.now() + timedelta(seconds=self.timeout)
            self.logger.warning(f"Circuit breaker abierto después de {self.state.failures} fallos")

class CircuitBreakerOpenError(Exception):
    """Excepción lanzada cuando el circuit breaker está abierto"""
    pass

class RetryStrategy:
    """
    Estrategia de reintentos con backoff exponencial
    para operaciones fallidas.
    """
    
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.logger = logging.getLogger(__name__)
    
    async def execute_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        """Ejecuta una función con reintentos automáticos"""
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                return await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
                
            except Exception as e:
                last_exception = e
                
                if attempt == self.max_retries:
                    break
                
                delay = self.base_delay * (2 ** attempt)  # Backoff exponencial
                self.logger.warning(f"Intento {attempt + 1} falló, reintentando en {delay}s: {e}")
                await asyncio.sleep(delay)
        
        raise last_exception