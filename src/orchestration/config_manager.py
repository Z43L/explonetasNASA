from typing import Dict, Any, Optional
from dataclasses import dataclass, field
import yaml
import json
from pathlib import Path
import logging
from datetime import datetime

@dataclass
class AgentConfig:
    """Configuración para un agente específico"""
    enabled: bool = True
    execution_interval: int = 3600  # segundos
    timeout: int = 300
    retry_attempts: int = 3
    specific_settings: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SystemConfig:
    """Configuración completa del sistema"""
    system_name: str = "Exoplanet Vector Database System"
    version: str = "1.0.0"
    
    # Configuración de agentes
    agents: Dict[str, AgentConfig] = field(default_factory=dict)
    
    # Configuración de base de datos
    database: Dict[str, Any] = field(default_factory=dict)
    
    # Configuración de API
    api_settings: Dict[str, Any] = field(default_factory=dict)
    
    # Configuración de monitorización
    monitoring: Dict[str, Any] = field(default_factory=dict)

class ConfigManager:
    """
    Gestor de configuración unificado para todo el sistema.
    Soporta configuración por entorno y actualización en caliente.
    """
    
    def __init__(self, config_path: str = "config/system_config.yaml"):
        self.config_path = Path(config_path)
        self.config: Optional[SystemConfig] = None
        self.last_loaded: Optional[datetime] = None
        self.logger = logging.getLogger(__name__)
        
        self.load_config()
    
    def load_config(self):
        """Carga la configuración desde archivo"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    config_data = yaml.safe_load(f)
                
                self.config = self._create_system_config(config_data)
                self.last_loaded = datetime.now()
                self.logger.info("Configuración cargada exitosamente")
            else:
                self.logger.warning("Archivo de configuración no encontrado, usando valores por defecto")
                self.config = SystemConfig()
                
        except Exception as e:
            self.logger.error(f"Error cargando configuración: {e}")
            self.config = SystemConfig()
    
    def _create_system_config(self, config_data: Dict[str, Any]) -> SystemConfig:
        """Crea objeto SystemConfig desde datos YAML"""
        agents_config = {}
        for agent_name, agent_data in config_data.get('agents', {}).items():
            agents_config[agent_name] = AgentConfig(**agent_data)
        
        return SystemConfig(
            system_name=config_data.get('system_name', 'Exoplanet Vector Database System'),
            version=config_data.get('version', '1.0.0'),
            agents=agents_config,
            database=config_data.get('database', {}),
            api_settings=config_data.get('api_settings', {}),
            monitoring=config_data.get('monitoring', {})
        )
    
    def get_agent_config(self, agent_name: str) -> AgentConfig:
        """Obtiene configuración para un agente específico"""
        if self.config and agent_name in self.config.agents:
            return self.config.agents[agent_name]
        return AgentConfig()  # Configuración por defecto
    
    def update_config(self, new_config: Dict[str, Any]):
        """Actualiza la configuración en caliente"""
        try:
            # Validar nueva configuración
            validated_config = self._validate_config(new_config)
            
            # Actualizar configuración
            self.config = self._create_system_config(validated_config)
            
            # Guardar en archivo
            with open(self.config_path, 'w') as f:
                yaml.dump(validated_config, f, default_flow_style=False)
            
            self.last_loaded = datetime.now()
            self.logger.info("Configuración actualizada exitosamente")
            
            # Notificar a los componentes del sistema
            self._notify_config_change()
            
        except Exception as e:
            self.logger.error(f"Error actualizando configuración: {e}")
            raise
    
    def _validate_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Valida la configuración antes de aplicarla"""
        # Validaciones básicas
        required_sections = ['agents', 'database', 'api_settings']
        for section in required_sections:
            if section not in config:
                raise ValueError(f"Sección requerida faltante: {section}")
        
        # Validaciones específicas
        if 'timeout' in config.get('api_settings', {}):
            timeout = config['api_settings']['timeout']
            if timeout < 1 or timeout > 300:
                raise ValueError("Timeout debe estar entre 1 y 300 segundos")
        
        return config
    
    def _notify_config_change(self):
        """Notifica a los componentes del sistema sobre cambios de configuración"""
        # En una implementación real, esto publicaría un evento en el event bus
        self.logger.info("Notificando componentes sobre cambio de configuración")