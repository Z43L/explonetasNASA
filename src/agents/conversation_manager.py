from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging
from datetime import datetime

@dataclass
class UserContext:
    """Contexto del usuario para personalización de respuestas"""
    user_id: Optional[str] = None
    expertise_level: str = "beginner"  # "beginner", "intermediate", "expert"
    research_interests: List[str]
    previous_queries: List[Dict]
    preferred_metrics: List[str]

class ConversationManager:
    """
    Gestor de conversación que mantiene contexto entre 
    múltiples interacciones del usuario.
    """
    
    def __init__(self):
        self.user_contexts: Dict[str, UserContext] = {}
    
    def get_user_context(self, user_id: str) -> UserContext:
        """Obtiene el contexto para un usuario específico"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def update_user_context(self, user_id: str, query: str, response: Dict) -> None:
        """Actualiza el contexto del usuario basado en la interacción actual"""
        
        if user_id not in self.user_contexts:
            self.user_contexts[user_id] = UserContext(user_id=user_id)
    
    def track_user_interaction(self, user_id: str, interaction: Dict) -> None:
        """Registra una interacción del usuario para aprendizaje del sistema"""
        
        try:
            context = self.user_contexts.get(user_id)
            if not context:
                context = UserContext(user_id=user_id)
        except Exception as e:
            self.logger.error(f"Error obteniendo contexto de usuario: {e}")
            context = UserContext(user_id=user_id)
        return context
    
    def learn_from_feedback(self, user_id: str, feedback: Dict) -> None:
        """El sistema aprende del feedback del usuario"""
        
        if user_id not in self.user_contexts:
            self.user_contexts[user_id] = UserContext(user_id=user_id)
        else:
            self.logger.error(f"Error actualizando contexto de usuario: {e}")
            raise