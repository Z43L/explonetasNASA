from typing import Dict, Any, Optional
import asyncio
import logging
from datetime import datetime

from src.orchestration.event_bus import EventBus, SystemEvent, EventType
from src.orchestration.workflow_manager import WorkflowManager
from src.orchestration.state_manager import DistributedStateManager
from src.orchestration.monitoring_system import MonitoringSystem
from src.orchestration.config_manager import ConfigManager

class SystemOrchestrator:
    """
    Orquestador principal del sistema que coordina todos los componentes
    y asegura el funcionamiento armónico del ecosistema.
    """
    
    def __init__(self, config_path: str = "config/system_config.yaml"):
        # Componentes del sistema
        self.event_bus = EventBus()
        self.workflow_manager = WorkflowManager(self.event_bus)
        self.state_manager = DistributedStateManager()
        self.monitoring_system = MonitoringSystem()
        self.config_manager = ConfigManager(config_path)
        
        # Agentes del sistema
        self.agents: Dict[str, Any] = {}
        
        self.logger = logging.getLogger(__name__)
        self.is_running = False
        
        self._setup_event_handlers()
        self._initialize_agents()
    
    def _setup_event_handlers(self):
        """Configura manejadores de eventos del sistema"""
        self.event_bus.subscribe(EventType.DATA_UPDATE_AVAILABLE, self._handle_data_update)
        self.event_bus.subscribe(EventType.USER_QUERY_RECEIVED, self._handle_user_query)
        self.event_bus.subscribe(EventType.SYSTEM_ERROR, self._handle_system_error)
    
    def _initialize_agents(self):
        """Inicializa todos los agentes del sistema"""
        from src.agents.data_collector import CosmicArchivist
        from src.agents.data_preprocessor import UniversalTranslator
        from src.agents.similarity_detective import SimilarityDetective
        from src.agents.mission_director import MissionDirector
        
        # Inicializar agentes según configuración
        config = self.config_manager.config
        
        if config.agents.get('cosmic_archivist', AgentConfig()).enabled:
            self.agents['cosmic_archivist'] = CosmicArchivist()
            self.state_manager.update_agent_state('cosmic_archivist', 'initialized')
        
        if config.agents.get('universal_translator', AgentConfig()).enabled:
            self.agents['universal_translator'] = UniversalTranslator()
            self.state_manager.update_agent_state('universal_translator', 'initialized')
        
        if config.agents.get('similarity_detective', AgentConfig()).enabled:
            self.agents['similarity_detective'] = SimilarityDetective()
            self.state_manager.update_agent_state('similarity_detective', 'initialized')
        
        if config.agents.get('mission_director', AgentConfig()).enabled:
            self.agents['mission_director'] = MissionDirector()
            self.state_manager.update_agent_state('mission_director', 'initialized')
    
    async def start_system(self):
        """Inicia el sistema completo"""
        self.is_running = True
        self.logger.info("Iniciando sistema de orquestación...")
        
        # Actualizar estado del sistema
        self.state_manager.system_state = SystemState.READY
        
        # Iniciar tareas en segundo plano
        background_tasks = [
            asyncio.create_task(self._health_check_loop()),
            asyncio.create_task(self._metrics_loop()),
            asyncio.create_task(self._scheduled_workflows_loop())
        ]
        
        self.logger.info("Sistema de orquestación iniciado exitosamente")
        
        try:
            await asyncio.gather(*background_tasks)
        except Exception as e:
            self.logger.error(f"Error en sistema de orquestación: {e}")
            await self.stop_system()
    
    async def stop_system(self):
        """Detiene el sistema de manera controlada"""
        self.is_running = False
        self.logger.info("Deteniendo sistema de orquestación...")
        
        # Actualizar estado del sistema
        self.state_manager.system_state = SystemState.MAINTENANCE
        
        # Detener agentes
        for agent_name, agent in self.agents.items():
            if hasattr(agent, 'stop'):
                await agent.stop()
            self.state_manager.update_agent_state(agent_name, 'stopped')
        
        self.logger.info("Sistema de orquestación detenido exitosamente")
    
    async def _health_check_loop(self):
        """Bucle de verificación de salud del sistema"""
        while self.is_running:
            try:
                # Actualizar estado de los agentes
                for agent_name, agent in self.agents.items():
                    if hasattr(agent, 'get_status'):
                        status = await agent.get_status()
                        self.state_manager.update_agent_state(agent_name, status)
                
                # Verificar salud general del sistema
                system_health = self.state_manager.get_system_health()
                if system_health['health_percentage'] < 80:
                    self.logger.warning(f"Salud del sistema baja: {system_health['health_percentage']}%")
                
                await asyncio.sleep(30)  # Verificar cada 30 segundos
                
            except Exception as e:
                self.logger.error(f"Error en health check: {e}")
                await asyncio.sleep(60)
    
    async def _metrics_loop(self):
        """Bucle de actualización de métricas"""
        while self.is_running:
            try:
                self.monitoring_system.update_system_metrics()
                await asyncio.sleep(60)  # Actualizar cada minuto
            except Exception as e:
                self.logger.error(f"Error actualizando métricas: {e}")
                await asyncio.sleep(60)
    
    async def _scheduled_workflows_loop(self):
        """Bucle de ejecución de flujos de trabajo programados"""
        while self.is_running:
            try:
                # Ejecutar actualización diaria de datos a las 2 AM
                now = datetime.now()
                if now.hour == 2 and now.minute == 0:
                    await self.workflow_manager.execute_workflow("daily_data_update")
                
                await asyncio.sleep(60)  # Verificar cada minuto
                
            except Exception as e:
                self.logger.error(f"Error en flujos de trabajo programados: {e}")
                await asyncio.sleep(300)  # Esperar 5 minutos antes de reintentar
    
    async def _handle_data_update(self, event: SystemEvent):
        """Maneja eventos de actualización de datos"""
        self.logger.info(f"Manejando actualización de datos: {event.data}")
        
        try:
            # Ejecutar pipeline de procesamiento de datos
            execution = await self.workflow_manager.execute_workflow(
                "daily_data_update",
                initial_data=event.data
            )
            
            if execution.status == WorkflowStatus.COMPLETED:
                self.logger.info("Procesamiento de datos completado exitosamente")
                
                # Publicar evento de finalización
                completion_event = SystemEvent(
                    event_type=EventType.VECTOR_DB_UPDATED,
                    source="system_orchestrator",
                    timestamp=datetime.now().timestamp(),
                    data={"execution_id": execution.workflow_id}
                )
                await self.event_bus.publish(completion_event)
                
        except Exception as e:
            self.logger.error(f"Error procesando actualización de datos: {e}")
    
    async def _handle_user_query(self, event: SystemEvent):
        """Maneja consultas de usuarios"""
        self.logger.info(f"Manejando consulta de usuario: {event.data.get('query')}")
        
        try:
            # Ejecutar pipeline de procesamiento de consultas
            execution = await self.workflow_manager.execute_workflow(
                "user_query_processing",
                initial_data=event.data
            )
            
            # Registrar métricas
            self.monitoring_system.record_query(
                duration=execution.results.get('execution_time', 0),
                success=execution.status == WorkflowStatus.COMPLETED
            )
            
        except Exception as e:
            self.logger.error(f"Error procesando consulta de usuario: {e}")
            self.monitoring_system.record_query(0, success=False)
    
    async def _handle_system_error(self, event: SystemEvent):
        """Maneja errores del sistema"""
        self.logger.error(f"Error del sistema recibido: {event.data}")
        
        # Implementar estrategias de recuperación según el tipo de error
        error_type = event.data.get('error_type')
        
        if error_type == "database_connection":
            await self._handle_database_error(event.data)
        elif error_type == "api_rate_limit":
            await self._handle_rate_limit_error(event.data)
        elif error_type == "agent_failure":
            await self._handle_agent_failure(event.data)
    
    async def _handle_database_error(self, error_data: Dict[str, Any]):
        """Maneja errores de base de datos"""
        self.logger.warning("Manejando error de base de datos, reintentando conexión...")
        # Implementar lógica de reconexión
        await asyncio.sleep(5)
    
    async def _handle_rate_limit_error(self, error_data: Dict[str, Any]):
        """Maneja errores de límite de tasa"""
        self.logger.warning("Límite de tasa excedido, esperando antes de reintentar...")
        await asyncio.sleep(60)  # Esperar 1 minuto
    
    async def _handle_agent_failure(self, error_data: Dict[str, Any]):
        """Maneja fallos de agentes"""
        agent_name = error_data.get('agent_name')
        self.logger.warning(f"Reiniciando agente fallido: {agent_name}")
        
        # Reiniciar el agente específico
        if agent_name in self.agents and hasattr(self.agents[agent_name], 'restart'):
            await self.agents[agent_name].restart()