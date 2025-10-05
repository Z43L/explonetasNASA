import asyncio
import time
from typing import Callable, Any, Optional
from dataclasses import dataclass
import logging

@dataclass
class RetryConfig:
    """Configuración para estrategias de reintento"""
    max_retries: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True

class CircuitBreaker:
    """
    Implementación de circuit breaker para prevenir fallos en cascada
    en llamadas a APIs externas.
    """
    
    def __init__(self, failure_threshold: int = 5, timeout: float = 60.0):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time: Optional[float] = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        self.logger = logging.getLogger(__name__)
    
    async def call(self, func: Callable[[], Any], *args, **kwargs) -> Any:
        """Ejecuta una función protegida por el circuit breaker"""
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise CircuitBreakerOpenError("Circuit breaker está OPEN")
        
        try:
            result = await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
            
            # Reiniciar contador en éxito
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
            self.failure_count = 0
            
            return result
            
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                self.logger.warning(f"Circuit breaker abierto después de {self.failure_count} fallos")
            
            raise

class CircuitBreakerOpenError(Exception):
    """Excepción lanzada cuando el circuit breaker está abierto"""
    pass

def async_retry(config: RetryConfig = None):
    """
    Decorator para reintentos asíncronos con backoff exponencial y jitter.
    """
    config = config or RetryConfig()
    
    def decorator(func):
        async def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(config.max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                    
                except Exception as e:
                    last_exception = e
                    
                    if attempt == config.max_retries:
                        break
                    
                    # Calcular delay con backoff exponencial
                    delay = config.base_delay * (config.exponential_base ** attempt)
                    delay = min(delay, config.max_delay)
                    
                    # Añadir jitter para evitar sincronización
                    if config.jitter:
                        delay = delay * (0.5 + 0.5 * time.time() % 1)
                    
                    logging.warning(
                        f"Intento {attempt + 1}/{config.max_retries} falló. "
                        f"Reintentando en {delay:.2f}s. Error: {e}"
                    )
                    
                    await asyncio.sleep(delay)
            
            raise last_exception
        
        return wrapper
    return decorator