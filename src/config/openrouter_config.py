import os
from typing import Optional
from dataclasses import dataclass

@dataclass
class OpenRouterConfig:
    """Configuración para OpenRouter API"""

    api_key: str
    base_url: str = "https://openrouter.ai/api/v1"
    model: str = "gpt-4o-mini"
    max_tokens: int = 4000
    temperature: float = 0.1
    timeout: int = 30

    @classmethod
    def from_env(cls) -> 'OpenRouterConfig':
        """Crea configuración desde variables de entorno"""
        return cls(
            api_key=os.getenv('OPENROUTER_API_KEY', ''),
            base_url=os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1'),
            model=os.getenv('OPENROUTER_MODEL', 'gpt-4o-mini'),
            max_tokens=int(os.getenv('OPENROUTER_MAX_TOKENS', '4000')),
            temperature=float(os.getenv('OPENROUTER_TEMPERATURE', '0.1')),
            timeout=int(os.getenv('OPENROUTER_TIMEOUT', '30'))
        )

    def validate(self) -> bool:
        """Valida que la configuración sea correcta"""
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY no está configurada")
        if not self.api_key.startswith('sk-or-v1-'):
            raise ValueError("OPENROUTER_API_KEY debe comenzar con 'sk-or-v1-'")
        return True

# Instancia global de configuración
openrouter_config = OpenRouterConfig.from_env()