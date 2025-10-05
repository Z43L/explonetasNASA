from dataclasses import dataclass
from typing import Dict
import os
from dotenv import load_dotenv

# Cargar variables desde .env en el arranque
load_dotenv()

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

@dataclass
class OpenAIConfig:
    """Configuración para OpenAI/OpenRouter API"""
    
    api_key: str = None
    model: str = os.getenv("OPENROUTER_MODEL") or os.getenv("OPENAI_MODEL") or "openrouter/auto"
    temperature: float = 0.1
    max_tokens: int = 1000
    request_timeout: int = 30
    
    def __post_init__(self):
        # Preferir OPENROUTER_API_KEY y configurar entorno para compatibilidad con clientes OpenAI/LangChain
        if self.api_key is None:
            self.api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
        
        # Propagar a variables usadas por librerías
        if self.api_key:
            os.environ.setdefault("OPENAI_API_KEY", self.api_key)
            # Base URL para OpenRouter compatible con OpenAI/LangChain
            os.environ.setdefault("OPENAI_API_BASE", OPENROUTER_BASE_URL)
        
        # No lanzar excepción para permitir funcionamiento en modos sin clave
        # Se recomienda definir OPENROUTER_API_KEY en .env
    
    def get_chat_config(self) -> Dict:
        """Configuración para chat completion"""
        return {
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "timeout": self.request_timeout
        }

# Configuración global
openai_config = OpenAIConfig()