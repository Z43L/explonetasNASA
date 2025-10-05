from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import logging
from datetime import datetime
from .event_bus import EventBus

class WorkflowStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class WorkflowStep:
    """Paso individual en un flujo de trabajo"""
    name: str
    action: Callable
    dependencies: List[str] = field(default_factory=list)
    timeout: int = 300  # segundos
    retry_attempts: int = 3

@dataclass
class WorkflowExecution:
    """Ejecución de un flujo de trabajo específico"""
    workflow_id: str
    status: WorkflowStatus
    steps: Dict[str, WorkflowStep]
    current_step: Optional[str] = None
    results: Dict[str, Any] = field(default_factory=dict)
    errors: Dict[str, str] = field(default_factory=dict)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class WorkflowManager:
    """
    Gestor de flujos de trabajo que coordina la ejecución de tareas
    complejas a través de múltiples agentes.
    """
    
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.workflows: Dict[str, Dict[str, WorkflowStep]] = {}
        self.executions: Dict[str, WorkflowExecution] = {}
        self.logger = logging.getLogger(__name__)
        
        self._register_system_workflows()
    
    def _register_system_workflows(self):
        """Registra los flujos de trabajo del sistema"""
        # Flujo de trabajo de actualización diaria
        self.workflows["daily_data_update"] = {
            "collect_data": WorkflowStep(
                name="collect_data",
                action=self._execute_data_collection,
                dependencies=[]
            ),
            "preprocess_data": WorkflowStep(
                name="preprocess_data",
                action=self._execute_preprocessing,
                dependencies=["collect_data"]
            ),
            "update_database": WorkflowStep(
                name="update_database",
                action=self._execute_database_update,
                dependencies=["preprocess_data"]
            ),
            "analyze_similarities": WorkflowStep(
                name="analyze_similarities",
                action=self._execute_similarity_analysis,
                dependencies=["update_database"]
            )
        }
        
        # Flujo de trabajo de consulta de usuario
        self.workflows["user_query_processing"] = {
            "analyze_query": WorkflowStep(
                name="analyze_query",
                action=self._execute_query_analysis,
                dependencies=[]
            ),
            "execute_search": WorkflowStep(
                name="execute_search",
                action=self._execute_similarity_search,
                dependencies=["analyze_query"]
            ),
            "synthesize_response": WorkflowStep(
                name="synthesize_response",
                action=self._execute_response_synthesis,
                dependencies=["execute_search"]
            )
        }
    
    async def execute_workflow(self, workflow_id: str, initial_data: Dict[str, Any] = None) -> WorkflowExecution:
        """Ejecuta un flujo de trabajo completo"""
        if workflow_id not in self.workflows:
            raise ValueError(f"Flujo de trabajo no encontrado: {workflow_id}")
        
        execution = WorkflowExecution(
            workflow_id=workflow_id,
            status=WorkflowStatus.RUNNING,
            steps=self.workflows[workflow_id],
            start_time=datetime.now(),
            results=initial_data or {}
        )
        
        self.executions[execution.workflow_id] = execution
        self.logger.info(f"Iniciando ejecución de flujo de trabajo: {workflow_id}")
        
        try:
            # Ejecutar pasos en orden topológico
            steps_order = self._calculate_execution_order(execution.steps)
            
            for step_name in steps_order:
                execution.current_step = step_name
                step = execution.steps[step_name]
                
                self.logger.info(f"Ejecutando paso: {step_name}")
                await self._execute_workflow_step(execution, step)
            
            execution.status = WorkflowStatus.COMPLETED
            execution.end_time = datetime.now()
            
            self.logger.info(f"Flujo de trabajo completado: {workflow_id}")
            
        except Exception as e:
            execution.status = WorkflowStatus.FAILED
            execution.end_time = datetime.now()
            self.logger.error(f"Flujo de trabajo falló: {workflow_id}, error: {e}")
        
        return execution
    
    async def _execute_workflow_step(self, execution: WorkflowExecution, step: WorkflowStep):
        """Ejecuta un paso individual del flujo de trabajo"""
        for attempt in range(step.retry_attempts):
            try:
                result = await asyncio.wait_for(
                    step.action(execution.results),
                    timeout=step.timeout
                )
                execution.results[step.name] = result
                return
                
            except asyncio.TimeoutError:
                self.logger.warning(f"Timeout en paso {step.name}, intento {attempt + 1}")
            except Exception as e:
                self.logger.error(f"Error en paso {step.name}, intento {attempt + 1}: {e}")
                if attempt == step.retry_attempts - 1:
                    raise
        
        raise Exception(f"Paso {step.name} falló después de {step.retry_attempts} intentos")
    
    def _calculate_execution_order(self, steps: Dict[str, WorkflowStep]) -> List[str]:
        """Calcula el orden de ejecución basado en dependencias"""
        # Implementación de orden topológico
        visited = set()
        temp_visited = set()
        order = []
        
        def visit(step_name):
            if step_name in temp_visited:
                raise ValueError("Dependencias cíclicas detectadas")
            if step_name not in visited:
                temp_visited.add(step_name)
                for dependency in steps[step_name].dependencies:
                    visit(dependency)
                temp_visited.remove(step_name)
                visited.add(step_name)
                order.append(step_name)
        
        for step_name in steps:
            if step_name not in visited:
                visit(step_name)
        
        return order
    
    # Métodos de acción para los flujos de trabajo
    async def _execute_data_collection(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Ejecuta la recolección de datos"""
        from src.agents.data_collector import CosmicArchivist
        
        archivist = CosmicArchivist()
        data, metrics = await archivist.collect_daily_updates()
        
        return {
            "collected_data": data,
            "collection_metrics": metrics
        }
    
    async def _execute_similarity_search(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Ejecuta búsqueda por similitud"""
        from src.agents.similarity_detective import SimilarityDetective
        from src.database.vector_db import DatabaseManager
        
        query_vector = context.get("query_vector")
        detective = SimilarityDetective(DatabaseManager.get_instance())
        
        results = detective.find_similar_planets(
            query_vector=query_vector,
            top_k=context.get("top_k", 10)
        )
        
        return {
            "similarity_results": results,
            "search_metrics": {
                "results_count": len(results),
                "execution_time": context.get("execution_time", 0)
            }
        }