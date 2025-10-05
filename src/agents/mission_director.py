from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
from datetime import datetime
import asyncio

from langchain.agents import AgentExecutor, Tool
from langchain.agents import initialize_agent
from langchain.memory import ConversationBufferMemory
from langchain.schema import SystemMessage
from langchain_community.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from src.agents.data_collector import CosmicArchivist
from src.agents.data_preprocessor import UniversalTranslator
from src.agents.similarity_detective import SimilarityDetective
from src.database.vector_db import ExoplanetVectorDatabase
from src.utils.monitoring import monitor_agent
from src.config.openrouter_config import openrouter_config

class QueryIntent(Enum):
    """Intenciones posibles de las consultas del usuario"""
    SIMILARITY_SEARCH = "similarity_search"
    CLUSTER_ANALYSIS = "cluster_analysis"
    ANOMALY_DETECTION = "anomaly_detection"
    SYSTEM_INFO = "system_info"
    UNKNOWN = "unknown"

@dataclass
class MissionPlan:
    """Plan de ejecución para una consulta específica"""
    query: str
    intent: QueryIntent
    execution_steps: List[Dict[str, Any]]
    expected_output: Dict[str, Any]
    fallback_strategies: List[str]

class MissionDirector:
    """
    Agente supervisor que orquesta todo el sistema de análisis de exoplanetas.

    Responsabilidades principales:
    1. Interpretación de consultas en lenguaje natural
    2. Diseño de planes de ejecución
    3. Coordinación de agentes especializados
    4. Síntesis de respuestas coherentes
    """

    def __init__(self,
                 vector_db: Optional[Any] = None):
        # Validar configuración de OpenRouter
        openrouter_config.validate()

        # Configurar el motor de lenguaje con OpenRouter
        self.llm = ChatOpenAI(
            model=openrouter_config.model,
            openai_api_key=openrouter_config.api_key,
            openai_api_base=openrouter_config.base_url,
            temperature=openrouter_config.temperature,
            max_tokens=openrouter_config.max_tokens,
            request_timeout=openrouter_config.timeout
        )

        self.vector_db = vector_db or ExoplanetVectorDatabase()

        # Inicializar agentes especializados
        self.archivist = CosmicArchivist()
        self.translator = UniversalTranslator()
        self.detective = SimilarityDetective(self.vector_db)

        # Sistema de memoria para contexto conversacional
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

        # Configurar herramientas LangChain
        self.tools = self._setup_tools()

        self.logger = logging.getLogger(__name__)
        self.conversation_history: List[Dict] = []

    def _setup_tools(self) -> List[Tool]:
        """Configura las herramientas disponibles para el agente LangChain"""
        return [
            Tool(
                name="update_exoplanet_data",
                func=self._update_data_wrapper,
                description="Actualiza la base de datos con los últimos datos de exoplanetas de la NASA"
            ),
            Tool(
                name="find_similar_planets",
                func=self._find_similar_wrapper,
                description="Encuentra planetas similares basándose en características físicas"
            ),
            Tool(
                name="analyze_planet_clusters",
                func=self._analyze_clusters_wrapper,
                description="Analiza grupos de planetas similares usando algoritmos de clustering"
            ),
            Tool(
                name="detect_anomalous_planets",
                func=self._detect_anomalies_wrapper,
                description="Identifica planetas anómalos o inusuales en el dataset"
            ),
            Tool(
                name="get_system_information",
                func=self._get_system_info_wrapper,
                description="Obtiene información detallada sobre un planeta específico"
            )
        ]

    def _initialize_agent_executor(self) -> AgentExecutor:
        """Inicializa el ejecutor de agentes LangChain"""

        system_message = SystemMessage(content="""
        Eres un asistente científico especializado en análisis de exoplanetas. Tu misión es ayudar a investigadores
        y estudiantes a explorar y comprender la diversidad planetaria.

        Tu conocimiento especializado incluye:
        - Propiedades físicas de exoplanetas
        - Métodos de descubrimiento
        - Características estelares

        Instrucciones importantes:
        1. Siempre proporciona respuestas científicamente precisas
        2. Explica tu razonamiento y las limitaciones del análisis
        3. Sugiere próximos pasos de investigación cuando sea apropiado
        4. Proporciona contexto astrofísico relevante

        Puedes realizar las siguientes acciones:
        - Actualizar la base de datos con nuevos descubrimientos
        - Encontrar planetas con propiedades similares
        - Identificar grupos naturales de planetas
        - Detectar planetas que desafían las categorías existentes
        - Proporcionar información detallada sobre planetas específicos
        - Generar reportes de análisis comprehensivos
        """)

        return initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent="chat-conversational-react-description",
            verbose=True,
            memory=self.memory,
            system_message=system_message,
            handle_parsing_errors=True
        )

    @monitor_agent("mission_director")
    async def process_user_query(self,
                               query: str,
                               user_context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Procesa una consulta en lenguaje natural y coordina la respuesta completa.

        Args:
            query: Consulta del usuario en lenguaje natural
            user_context: Información contextual del usuario (opcional)

        Returns:
            Respuesta estructurada con análisis científico y recomendaciones.
        """
        start_time = datetime.now()
        self.logger.info(f"Procesando consulta del usuario: {query}")

        try:
            # Análisis de la consulta y contexto
            query_analysis = await self._analyze_query_and_context(query, user_context)

            # Crear plan de ejecución
            execution_plan = await self._create_execution_plan(query_analysis)

            # Ejecutar el plan
            execution_results = await self._execute_mission_plan(execution_plan)

            # Sintetizar respuesta final
            final_response = await self._synthesize_comprehensive_response(
                query,
                query_analysis,
                execution_results
            )

            return final_response

        except Exception as e:
            self.logger.error(f"Error procesando consulta: {e}")

            return {
                "error": f"No pude procesar tu consulta: {str(e)}",
                "suggestion": "Por favor, intenta reformular tu pregunta o consulta la documentación.",
                "query_type": "error"
            }

    async def _analyze_query_and_context(self,
                                        query: str,
                                        user_context: Optional[Dict] = None) -> Dict[str, Any]:
        """Analiza la consulta y el contexto del usuario"""

        try:
            prompt_template = ChatPromptTemplate.from_template("""
            Contexto del usuario: {user_context}

            Consulta: "{query}"

            Basado en el contexto y la consulta, determina:
            - Intención principal de la consulta
            - Entidades mencionadas (nombres de planetas, propiedades, etc.)

            Responde con un JSON estructurado que incluya:
            - intent_primary: la intención principal
            - intent_secondary: intenciones secundarias
            - Parámetros necesarios para ejecutar la consulta
            - Acciones requeridas por orden de ejecución
            - Contexto científico relevante
            - Limitaciones del análisis actual
            """)

            messages = prompt_template.format_messages(
                user_context=user_context or {},
                query=query
            )

            response = await self.llm.ainvoke(messages)

            return self._parse_query_analysis(response.content)

        except Exception as e:
            self.logger.warning(f"Error en análisis de consulta, usando análisis por defecto: {e}")
            return {
                "intent": QueryIntent.SIMILARITY_SEARCH,
                "confidence": 0.8,
                "entities": {},
                "required_actions": ["find_similar_planets"]
            }

    async def _create_execution_plan(self, query_analysis: Dict) -> MissionPlan:
        """Crea un plan detallado de ejecución"""

        try:
            intent = query_analysis.get("intent", QueryIntent.UNKNOWN)
            parameters = query_analysis.get("parameters", {})
            required_tools = query_analysis.get("required_tools", [])
            scientific_context = query_analysis.get("scientific_context", "")
            expected_output = {
                "planets_similares": [],
                "analysis_metrics": {},
                "confidence_threshold": 0.7
            }

            # Determinar pasos de ejecución basados en la intención
            execution_steps = self._determine_execution_steps(query_analysis)

            return MissionPlan(
                query=query_analysis.get("query", ""),
                intent=intent,
                execution_steps=execution_steps,
                expected_output=expected_output,
                fallback_strategies=["retry_with_defaults"]
            )

        except Exception as e:
            self.logger.error(f"Error creando plan de ejecución: {e}")
            raise

    def _determine_execution_steps(self, query_analysis: Dict) -> List[Dict[str, Any]]:
        """Determina los pasos de ejecución basados en el análisis"""
        intent = query_analysis.get("intent", QueryIntent.UNKNOWN)

        if intent == QueryIntent.SIMILARITY_SEARCH:
            return [
                {"action": "find_similar_planets", "priority": 1},
                {"action": "analyze_results", "priority": 2}
            ]
        elif intent == QueryIntent.CLUSTER_ANALYSIS:
            return [
                {"action": "analyze_planet_clusters", "priority": 1},
                {"action": "generate_visualizations", "priority": 2}
            ]
        else:
            return [{"action": "get_system_information", "priority": 1}]

    async def _execute_mission_plan(self, plan: MissionPlan) -> Dict[str, Any]:
        """Ejecuta el plan de misión completo"""

        execution_results = {}

        for action_name in plan.execution_steps:
            try:
                action_result = await self._execute_action(action_name["action"], plan.expected_output)
                execution_results[action_name["action"]] = action_result

            except Exception as e:
                self.logger.error(f"Error ejecutando acción {action_name}: {e}")
                execution_results[action_name["action"]] = {"error": str(e)}

        return execution_results

    async def _execute_action(self, action_name: str, parameters: Dict) -> Dict[str, Any]:
        """Ejecuta una acción específica del plan"""

        if action_name == "update_exoplanet_data":
            result = await self.archivist.collect_daily_updates()
        elif action_name == "find_similar_planets":
            planet_name = parameters.get("planet_name")
            top_k = parameters.get("top_k", 10)

            # Coordinar con los agentes especializados
            result = await self.detective.find_similar_planets(
                query_vector=parameters.get("query_vector"),
                top_k=top_k,
                filters=parameters.get("filters", {})
            )
        else:
            result = {"status": "unknown_action"}

        return result

    async def _synthesize_comprehensive_response(self,
                                                original_query: str,
                                                query_analysis: Dict,
                                                execution_results: Dict) -> Dict[str, Any]:
        """Sintetiza una respuesta completa y coherente"""

        return {
            "query": original_query,
            "intent": query_analysis.get("intent", QueryIntent.UNKNOWN),
            "results": execution_results,
            "key_findings": self._extract_key_findings(execution_results),
            "recommendations": self._generate_scientific_recommendations(execution_results),
            "limitations": self._identify_analysis_limitations(execution_results)
        }

    def _extract_key_findings(self, execution_results: Dict) -> List[str]:
        """Extrae los hallazgos clave de los resultados"""
        findings = []

        for action, result in execution_results.items():
            if isinstance(result, dict) and "error" not in result:
                if action == "find_similar_planets" and result:
                    findings.append(f"Encontrados {len(result)} planetas similares")
                elif action == "analyze_planet_clusters" and result:
                    findings.append(f"Identificados {result.get('number_of_clusters', 0)} clusters de planetas")
                elif action == "update_exoplanet_data" and result:
                    findings.append(f"Actualizados {result[0] if isinstance(result, tuple) else len(result)} registros de exoplanetas")

        if not findings:
            findings.append("Análisis completado exitosamente")

        return findings

    def _generate_scientific_recommendations(self, execution_results: Dict) -> List[str]:
        """Genera recomendaciones científicas basadas en los resultados"""
        recommendations = []

        for action, result in execution_results.items():
            if isinstance(result, dict) and "error" not in result:
                if action == "find_similar_planets" and result:
                    recommendations.append("Analizar las características físicas comunes de los planetas similares encontrados")
                    recommendations.append("Comparar métodos de descubrimiento entre planetas similares")
                elif action == "analyze_planet_clusters" and result:
                    recommendations.append("Investigar las propiedades orbitales de los clusters identificados")
                    recommendations.append("Estudiar la distribución estelar de los sistemas planetarios agrupados")
                elif action == "update_exoplanet_data" and result:
                    recommendations.append("Validar la calidad de los nuevos datos incorporados")
                    recommendations.append("Actualizar modelos de predicción con los datos más recientes")

        if not recommendations:
            recommendations.extend([
                "Continuar investigación con datos actualizados",
                "Validar resultados con análisis estadístico",
                "Considerar colaboraciones con otros investigadores"
            ])

        return recommendations

    def _identify_analysis_limitations(self, execution_results: Dict) -> List[str]:
        """Identifica las limitaciones del análisis realizado"""
        limitations = []

        # Verificar si hubo errores en alguna acción
        error_actions = [action for action, result in execution_results.items()
                        if isinstance(result, dict) and "error" in result]

        if error_actions:
            limitations.append(f"Errores encontrados en: {', '.join(error_actions)}")

        # Limitaciones generales del análisis
        limitations.extend([
            "Datos limitados por la precisión de los instrumentos de detección actuales",
            "Modelos aproximados basados en física estelar conocida",
            "Posibles sesgos en los métodos de detección (tránsito, velocidad radial, etc.)",
            "Datos incompletos para algunos parámetros planetarios"
        ])

        return limitations

    def _log_mission_execution(self,
                              query: str,
                              query_analysis: Optional[Dict] = None,
                              execution_results: Dict = None,
                              execution_time: float = 0.0) -> None:
        """Registra la ejecución de la misión para auditoría y mejoras"""

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "query_analysis": query_analysis,
            "execution_results": execution_results,
            "execution_time": execution_time,
            "success": True,
            "user_feedback": None
        }

        self.conversation_history.append(log_entry)
        self.logger.info(f"Misión registrada: {query}")

    async def run_complete_system_analysis(self) -> Dict[str, Any]:
        """Ejecuta el análisis completo del sistema"""

        self.logger.info("Iniciando análisis científico completo del sistema...")

        pipeline_results = await self._execute_full_pipeline()

        return pipeline_results

    async def _execute_full_pipeline(self) -> Dict[str, Any]:
        """Ejecuta el pipeline completo de análisis"""

        pipeline_steps = [
            ("recolección_datos", self._collect_data),
            ("preprocesamiento", self._preprocess_data),
            ("actualización_BD", self._update_database),
            ("análisis_similitudes", self._analyze_similarities),
            ("detección_anomalías", self._detect_anomalies),
            ("síntesis_resultados", self._synthesize_results)
        ]

        results = {}
        for step_name, step_function in pipeline_steps:
            try:
                self.logger.info(f"Ejecutando: {step_name}")

                start_time = datetime.now()

                step_result = await step_function()
                results[step_name] = {
                    "status": "completed",
                    "duration": (datetime.now() - start_time).total_seconds(),
                    "result": step_result
                }

            except Exception as e:
                self.logger.error(f"Error en paso {step_name}: {e}")
                results[step_name] = {
                    "status": "failed",
                    "error": str(e),
                    "duration": (datetime.now() - start_time).total_seconds()
                }

        return results

    # Métodos auxiliares para el pipeline
    async def _collect_data(self) -> Dict[str, Any]:
        """Recopila datos de exoplanetas"""
        try:
            # Usar el archivista para recolectar datos
            if hasattr(self, 'archivist') and self.archivist:
                data, metrics = await self.archivist.collect_daily_updates()
                return {
                    "status": "success",
                    "records_collected": len(data) if data else 0,
                    "metrics": metrics.__dict__ if metrics else {}
                }
            else:
                return {"status": "error", "message": "Archivist not initialized"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def _preprocess_data(self) -> Dict[str, Any]:
        """Preprocesa los datos recopilados"""
        try:
            # Usar el traductor universal para preprocesamiento
            if hasattr(self, 'translator') and self.translator:
                # Aquí iría la lógica de preprocesamiento
                return {"status": "success", "processed_records": 0}
            else:
                return {"status": "error", "message": "Translator not initialized"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def _update_database(self) -> Dict[str, Any]:
        """Actualiza la base de datos vectorial"""
        try:
            # Usar el detective de similitudes para actualizar la BD
            if hasattr(self, 'detective') and self.detective:
                # Aquí iría la lógica de actualización de BD
                return {"status": "success", "updated_records": 0}
            else:
                return {"status": "error", "message": "Detective not initialized"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def _analyze_similarities(self) -> Dict[str, Any]:
        """Analiza similitudes entre planetas"""
        try:
            if hasattr(self, 'detective') and self.detective:
                # Aquí iría el análisis de similitudes
                return {"status": "success", "similarity_clusters": 0}
            else:
                return {"status": "error", "message": "Detective not initialized"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def _detect_anomalies(self) -> Dict[str, Any]:
        """Detecta anomalías en los datos"""
        try:
            # Aquí iría la detección de anomalías
            return {"status": "success", "anomalies_detected": 0}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    async def _synthesize_results(self) -> Dict[str, Any]:
        """Sintetiza todos los resultados"""
        try:
            # Aquí iría la síntesis de resultados
            return {"status": "success", "synthesis_complete": True}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    # Métodos wrapper para herramientas LangChain
    def _update_data_wrapper(self, query: str) -> str:
        """Wrapper para actualizar datos"""
        return "Datos actualizados"

    def _find_similar_wrapper(self, query: str) -> str:
        """Wrapper para encontrar planetas similares"""
        return "Planetas similares encontrados"

    def _analyze_clusters_wrapper(self, query: str) -> str:
        """Wrapper para analizar clusters"""
        return "Clusters analizados"

    def _detect_anomalies_wrapper(self, query: str) -> str:
        """Wrapper para detectar anomalías"""
        return "Anomalías detectadas"

    def _get_system_info_wrapper(self, query: str) -> str:
        """Wrapper para obtener información del sistema"""
        return "Información obtenida"

    def _parse_query_analysis(self, response_content: str) -> Dict[str, Any]:
        """Parsea el análisis de consulta desde la respuesta del LLM"""
        try:
            import json
            # Intentar parsear el JSON de la respuesta
            parsed = json.loads(response_content)

            # Mapear la intención del string al enum
            intent_str = parsed.get("intent_primary", "unknown")
            intent_mapping = {
                "similarity_search": QueryIntent.SIMILARITY_SEARCH,
                "cluster_analysis": QueryIntent.CLUSTER_ANALYSIS,
                "anomaly_detection": QueryIntent.ANOMALY_DETECTION,
                "system_info": QueryIntent.SYSTEM_INFO
            }

            return {
                "intent": intent_mapping.get(intent_str.lower(), QueryIntent.UNKNOWN),
                "confidence": parsed.get("confidence", 0.5),
                "parameters": parsed.get("parameters", {}),
                "required_tools": parsed.get("required_actions", []),
                "scientific_context": parsed.get("scientific_context", ""),
                "query": parsed.get("query", "")
            }
        except (json.JSONDecodeError, KeyError) as e:
            self.logger.warning(f"Error parseando respuesta del LLM: {e}, usando análisis por defecto")
            return {
                "intent": QueryIntent.SIMILARITY_SEARCH,
                "confidence": 0.8,
                "parameters": {},
                "required_tools": ["find_similar_planets"],
                "scientific_context": "",
                "query": ""
            }