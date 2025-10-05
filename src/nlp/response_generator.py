from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import logging
from datetime import datetime

@dataclass
class GeneratedResponse:
    """Respuesta generada por el sistema"""
    answer: str
    supporting_data: List[Dict[str, Any]]
    confidence_metrics: Dict[str, float]
    suggested_next_steps: List[str]
    limitations: List[str]

class ResponseGenerator:
    """
    Sistema de generación de respuestas en lenguaje natural
    que combina resultados técnicos con explicación científica
    """

    def __init__(self, llm=None):
        self.llm = llm
        self.logger = logging.getLogger(__name__)

    def generate_natural_language_response(self,
                                           query: str,
                                           analysis_results: Dict[str, Any]) -> GeneratedResponse:
        """
        Genera una respuesta en lenguaje natural basada en:
        - La consulta original del usuario
        - Los resultados del análisis
        - El contexto científico
        """
        try:
            # Estructurar la respuesta
            structured_response = self._structure_response(query, analysis_results)

            return GeneratedResponse(
                answer=structured_response['answer'],
                supporting_data=structured_response['supporting_data'],
                confidence_metrics=structured_response['confidence_metrics'],
                suggested_next_steps=structured_response['suggested_next_steps'],
                limitations=structured_response['limitations']
            )

        except Exception as e:
            self.logger.error(f"Error generando respuesta: {e}")
            return GeneratedResponse("", [], {}, [], [])

    def _structure_response(self, query: str, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Estructura la respuesta final"""

        return {
            "answer": self._create_answer_text(query, analysis_results),
            "supporting_data": analysis_results.get('supporting_data', []),
            "confidence_metrics": self._calculate_confidence_metrics(analysis_results),
            "suggested_next_steps": self._generate_suggested_next_steps(analysis_results),
            "limitations": self._identify_limitations(analysis_results)
        }

    def _create_answer_text(self, query: str, analysis_results: Dict[str, Any]) -> str:
        """Crea el texto de respuesta en lenguaje natural"""
        # Generar respuesta basada en la intención identificada
        intent = analysis_results.get('intent')
        results_data = analysis_results.get('results', {})

        # Respuesta basada en plantillas para diferentes intenciones
        if intent == "SIMILARITY_SEARCH":
            return self._generate_similarity_search_response(query, results_data)
        elif intent == "CLUSTER_ANALYSIS":
            return self._generate_cluster_analysis_response(results_data)
        elif intent == "ANOMALY_DETECTION":
            return self._generate_anomaly_response(results_data)

        return "Respuesta generada por el sistema"

    def _generate_similarity_search_response(self, query: str, results_data: Dict) -> str:
        """Genera respuesta para búsqueda de similitud"""
        if not results_data or not isinstance(results_data, list):
            return f"No se encontraron planetas similares a la consulta: {query}"

        planet_count = len(results_data)
        if planet_count == 0:
            return f"No se encontraron planetas similares a la consulta: {query}"

        return f"Encontré {planet_count} planeta{'s' if planet_count != 1 else ''} similar{'es' if planet_count != 1 else ''} a la consulta: {query}"

    def _generate_cluster_analysis_response(self, results_data: Dict) -> str:
        """Genera respuesta para análisis de clusters"""
        if not results_data or not isinstance(results_data, dict):
            return "No se pudo completar el análisis de clusters"

        cluster_count = results_data.get('number_of_clusters', 0)
        if cluster_count == 0:
            return "No se identificaron clusters significativos en los datos"

        return f"Análisis de clusters completado: se identificaron {cluster_count} grupos naturales de planetas"

    def _generate_anomaly_response(self, results_data: Dict) -> str:
        """Genera respuesta para detección de anomalías"""
        if not results_data or not isinstance(results_data, dict):
            return "No se pudo completar la detección de anomalías"

        # Aquí iría lógica para contar anomalías detectadas
        return "Análisis de anomalías completado: se identificaron patrones inusuales en los datos"

    def _calculate_confidence_metrics(self, analysis_results: Dict[str, Any]) -> Dict[str, float]:
        """Calcula métricas de confianza"""
        confidence = 0.5  # Valor base

        # Ajustar confianza basada en la calidad de los resultados
        if analysis_results.get('results'):
            results = analysis_results['results']
            if isinstance(results, dict):
                # Si hay resultados exitosos, aumentar confianza
                successful_actions = [k for k, v in results.items()
                                    if isinstance(v, dict) and 'error' not in v]
                confidence += len(successful_actions) * 0.1

        return {"overall_confidence": min(1.0, confidence)}

    def _generate_suggested_next_steps(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Genera sugerencias de próximos pasos"""
        suggestions = []

        intent = analysis_results.get('intent')
        results = analysis_results.get('results', {})

        if intent == "SIMILARITY_SEARCH" and results:
            suggestions.append("Analizar las características físicas comunes de los planetas encontrados")
            suggestions.append("Comparar métodos de detección utilizados")

        elif intent == "CLUSTER_ANALYSIS" and results:
            suggestions.append("Investigar las propiedades orbitales de los clusters identificados")
            suggestions.append("Estudiar la distribución por tipo espectral de las estrellas")

        elif intent == "ANOMALY_DETECTION" and results:
            suggestions.append("Validar las anomalías detectadas con datos adicionales")
            suggestions.append("Investigar posibles sesgos en los métodos de observación")

        # Sugerencias generales
        if not suggestions:
            suggestions.extend([
                "Explorar más planetas en el catálogo",
                "Refinar criterios de búsqueda",
                "Consultar literatura científica reciente"
            ])

        return suggestions

    def _identify_limitations(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Identifica limitaciones del análisis"""
        limitations = []

        results = analysis_results.get('results', {})

        # Verificar errores en los resultados
        if isinstance(results, dict):
            error_actions = [k for k, v in results.items()
                           if isinstance(v, dict) and 'error' in v]
            if error_actions:
                limitations.append(f"Errores en el procesamiento de: {', '.join(error_actions)}")

        # Limitaciones científicas generales
        limitations.extend([
            "Datos limitados por la precisión instrumental actual",
            "Modelos físicos basados en teorías establecidas",
            "Posibles sesgos en los métodos de detección planetaria",
            "Datos incompletos para algunos parámetros astrofísicos"
        ])

        return limitations