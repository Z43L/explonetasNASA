from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
from datetime import datetime
import re
import json
from langchain_community.chat_models import ChatOpenAI
from src.config.openai_config import openai_config

class QueryIntent(Enum):
    """Intenciones de consulta identificadas por el sistema"""
    SIMILARITY_SEARCH = "similarity_search"
    CLUSTER_ANALYSIS = "cluster_analysis"
    ANOMALY_DETECTION = "anomaly_detection"
    SYSTEM_STATE = "system_state"
    DATA_EXPLORATION = "data_exploration"
    COMPARATIVE_ANALYSIS = "comparative_analysis"
    UNKNOWN = "unknown"

@dataclass
class QueryAnalysis:
    """Resultado completo del análisis de una consulta"""
    intent: QueryIntent
    confidence: float
    entities: Dict[str, Any]
    required_actions: List[str]
    scientific_context: str

class NaturalLanguageQueryProcessor:
    """
    Motor especializado en procesamiento de consultas en lenguaje natural
    para el sistema de exoplanetas.
    """
    
    def __init__(self):
        # Usar configuración centralizada de OpenRouter/OpenAI
        self.llm = ChatOpenAI(
            model=openai_config.model,
            temperature=openai_config.temperature,
            max_tokens=openai_config.max_tokens,
            request_timeout=openai_config.request_timeout
        )
        self.logger = logging.getLogger(__name__)
    
    async def process_natural_language_query(self, query: str) -> QueryAnalysis:
        """
        Procesa una consulta en lenguaje natural y extrae:
        - Intención principal y secundaria
        - Entidades mencionadas
        - Contexto científico relevante
        """
        try:
            # Preprocesamiento de la consulta
            processed_query = self._preprocess_query(query)
            
            # Análisis de intención
            intent_analysis = await self._analyze_query_intent(processed_query)
            
            return QueryAnalysis(
                intent=intent_analysis['intent'],
                confidence=intent_analysis['confidence'],
                entities=intent_analysis['entities'],
                required_actions=intent_analysis['required_actions'],
            scientific_context=intent_analysis['scientific_context']
            )
            
        except Exception as e:
            self.logger.error(f"Error procesando consulta en lenguaje natural: {e}")
            return QueryAnalysis(QueryIntent.UNKNOWN, 0.0, {}, [], "")
    
    def _preprocess_query(self, query: str) -> str:
        """Aplica preprocesamiento básico a la consulta"""
        # Convertir a minúsculas y limpiar caracteres especiales
        cleaned = re.sub(r'[^\w\s]', '', query.lower())
        return cleaned
    
    async def _analyze_query_intent(self, query: str) -> Dict[str, Any]:
        """Analiza la intención de la consulta del usuario"""
        # Palabras clave para cada intención
        intent_keywords = {
            QueryIntent.SIMILARITY_SEARCH: [
                'similar', 'parecido', 'comparar', 'como',
                'mismo tipo', 'características similares'
            ]
        }
        
        keyword_scores = {}
        
        for intent, keywords in intent_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in query:
                    score += 1
            keyword_scores[intent] = score
        
        if keyword_scores:
            best_intent = max(keyword_scores, key=keyword_scores.get)
            confidence = min(1.0, keyword_scores[best_intent] / len(keywords))
        else:
            best_intent = QueryIntent.UNKNOWN
            confidence = 0.0
        
        return {
            "intent": best_intent,
            "confidence": confidence,
            "entities": self._extract_entities(query)
        }
    
    def _extract_entities(self, query: str) -> Dict[str, Any]:
        """Extrae entidades de la consulta"""
        entities = {}
        
        # Extraer nombres de planetas
        planet_pattern = r'\b([A-Z][a-z]+-\d+[a-z]?|[A-Z]+_\d+[a-z]?)\b'
        
        planet_matches = re.findall(planet_pattern, query)
        if planet_matches:
            entities['planets'] = planet_matches
        
        return entities