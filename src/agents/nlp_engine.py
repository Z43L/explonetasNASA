from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import logging
from langchain_community.chat_models import ChatOpenAI
from src.config.openai_config import openai_config
from langchain.prompts import ChatPromptTemplate
import json
import re

class QueryIntent(Enum):
    """Intenciones de consulta identificadas por el sistema"""
    SIMILARITY_SEARCH = "similarity_search"
    CLUSTER_ANALYSIS = "cluster_analysis"
    ANOMALY_DETECTION = "anomaly_detection"
    DATA_UPDATE = "data_update"
    SYSTEM_INFO = "system_info"
    UNKNOWN = "unknown"

@dataclass
class QueryAnalysis:
    """Resultado del análisis de una consulta"""
    intent: QueryIntent
    confidence: float
    entities: Dict[str, Any]
    required_actions: List[str]
    scientific_context: str

class NaturalLanguageProcessor:
    """
    Motor de procesamiento de lenguaje natural para interpretar 
    consultas de usuarios sobre exoplanetas.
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
    
    async def analyze_query(self, query: str) -> 'QueryAnalysis':
        """
        Analiza una consulta en lenguaje natural y determina:
        - Intención principal y secundaria
        - Entidades mencionadas (nombres de planetas, propiedades)
        """
        try:
            # Preprocesamiento de la consulta
            processed_query = self._preprocess_query(query)
            
            # Clasificación de intención
            intent_result = await self._classify_intent(processed_query)
            
            return QueryAnalysis(
                intent=intent_result['intent'],
                confidence=intent_result['confidence'],
                entities=self._extract_entities(processed_query))
            
            return QueryAnalysis(
                intent=intent_result['intent'],
                confidence=intent_result['confidence'],
                entities=intent_result['entities'],
                required_actions=intent_result['required_actions'],
                scientific_context=intent_result['scientific_context']
            )
            
        except Exception as e:
            self.logger.error(f"Error en análisis NLP: {e}")
            return QueryAnalysis(QueryIntent.UNKNOWN, 0.0, {}, [])
            
        except Exception as e:
            self.logger.error(f"Error en análisis de consulta: {e}")
            return QueryAnalysis(QueryIntent.UNKNOWN, 0.0, {}, [])
    
    def _preprocess_query(self, query: str) -> str:
        """Aplica preprocesamiento básico a la consulta"""
        cleaned = re.sub(r'[^\w\s]', '', query.lower())
        return cleaned
    
    async def _classify_intent(self, query: str) -> Dict[str, Any]:
        """Clasifica la intención de una consulta"""
        # Análisis basado en patrones y palabras clave
        patterns = {
            QueryIntent.SIMILARITY_SEARCH: [
                r'similares? a',
                r'parecidos? a', 
                r'como',
                r'planetas comparables a'
            ]
        }
        
        intent_scores = {}
        for intent, pattern_list in patterns.items():
            for pattern in pattern_list:
                if re.search(pattern, query):
                    intent_scores[intent] = intent_scores.get(intent, 0) + 1
        
        if not intent_scores:
            return {
                "intent": QueryIntent.UNKNOWN,
                "confidence": 0.0,
                "entities": {},
                "required_actions": []
        }
        
        # Determinar intención con mayor confianza
        if intent_scores:
            best_intent = max(intent_scores, key=intent_scores.get)
            confidence = min(1.0, intent_scores[best_intent] / sum(intent_scores.values()))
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

        # Detección de nombres de planetas
        planet_pattern = r'\b(TRAPPIST-1e|Kepler-22b|HD_209458b)\b'
        matches = re.findall(planet_pattern, query)
        if matches:
            entities['planets'] = matches

        return entities