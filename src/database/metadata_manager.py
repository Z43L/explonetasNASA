from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import json

class MetadataFieldType(Enum):
    """Tipos d    def _build_filter_condition(self, field: MetadataField, criteria: Any) -> Optional[Dict]: campos de metadatos soportados"""
    TEXT = "text"
    NUMERIC = "numeric"
    CATEGORICAL = "categorical"
    BOOLEAN = "boolean"
    DATETIME = "datetime"

@dataclass
class MetadataField:
    """Definición de un campo de metadatos"""
    name: str
    field_type: MetadataFieldType
    searchable: bool = True
    filterable: bool = True
    description: str = ""
    constraints: Dict[str, Any] = field(default_factory=dict)

class MetadataManager:
    """
    Gestor de metadatos para búsquedas avanzadas y filtrado.
    """
    
    def __init__(self):
        self.metadata_schema = self._initialize_metadata_schema()
    
    def _initialize_metadata_schema(self) -> List[MetadataField]:
        """Inicializa el esquema de metadatos para exoplanetas"""
        return [
            MetadataField(
                name="planet_name",
                field_type=MetadataFieldType.TEXT,
                searchable=True,
                filterable=True,
                description="Nombre oficial del exoplaneta"
            ),
            MetadataField(
                name="discovery_year",
                field_type=MetadataFieldType.NUMERIC,
                searchable=True,
                filterable=True,
                description="Año de descubrimiento",
                constraints={"min": 1992, "max": 2024}  # Primer exoplaneta confirmado
            ),
            MetadataField(
                name="discovery_method",
                field_type=MetadataFieldType.CATEGORICAL,
                searchable=True,
                filterable=True,
                description="Método de descubrimiento",
                constraints={"allowed_values": [
                    "Transit", "Radial Velocity", "Microlensing", 
                    "Imaging", "Astrometry", "Other"
                ]}
            ),
            MetadataField(
                name="host_star_type",
                field_type=MetadataFieldType.CATEGORICAL,
                searchable=True,
                filterable=True,
                description="Tipo espectral de la estrella anfitriona",
                constraints={"allowed_values": ["O", "B", "A", "F", "G", "K", "M"]}
            ),
            MetadataField(
                name="planetary_mass",
                field_type=MetadataFieldType.NUMERIC,
                searchable=True,
                filterable=True,
                description="Masa planetaria en masas terrestres",
                constraints={"min": 0, "max": 10000}
            ),
            MetadataField(
                name="equilibrium_temperature",
                field_type=MetadataFieldType.NUMERIC,
                searchable=True,
                filterable=True,
                description="Temperatura de equilibrio en Kelvin",
                constraints={"min": 0, "max": 5000}
            ),
            MetadataField(
                name="habitability_index",
                field_type=MetadataFieldType.NUMERIC,
                searchable=True,
                filterable=True,
                description="Índice de habitabilidad estimado",
                constraints={"min": 0, "max": 1}
            ),
            MetadataField(
                name="data_quality_score",
                field_type=MetadataFieldType.NUMERIC,
                searchable=False,
                filterable=True,
                description="Score de calidad de datos (0-1)",
                constraints={"min": 0, "max": 1}
            )
        ]
    
    def validate_metadata(self, metadata: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Valida los metadatos contra el esquema definido.
        
        Args:
            metadata: Metadatos a validar
            
        Returns:
            Diccionario con errores de validación por campo
        """
        errors = {}
        
        for field in self.metadata_schema:
            value = metadata.get(field.name)
            
            if value is None and field.field_type != MetadataFieldType.BOOLEAN:
                continue  # Campos opcionales pueden ser None
                
            validation_error = self._validate_field(field, value)
            if validation_error:
                errors[field.name] = validation_error
        
        return errors
    
    def _validate_field(self, field: MetadataField, value: Any) -> List[str]:
        """Valida un campo individual contra su definición"""
        errors = []
        
        # Validar tipo de dato
        type_errors = self._validate_field_type(field.field_type, value)
        if type_errors:
            errors.extend(type_errors)
        
        # Validar restricciones específicas
        constraint_errors = self._validate_constraints(field, value)
        if constraint_errors:
            errors.extend(constraint_errors)
        
        return errors
    
    def create_metadata_filters(self, search_criteria: Dict[str, Any]) -> Dict[str, Any]:
        """
        Crea filtros de metadatos para consultas basadas en criterios de búsqueda.
        
        Args:
            search_criteria: Criterios de búsqueda del usuario
            
        Returns:
            Filtros en formato compatible con ChromaDB
        """
        filters = {}
        
        for field_name, criteria in search_criteria.items():
            field = next((f for f in self.metadata_schema if f.name == field_name), None)
            
            if not field or not field.filterable:
                continue
                
            filter_condition = self._build_filter_condition(field, criteria)
            if filter_condition:
                filters[field_name] = filter_condition
        
        return filters
    
    def _build_filter_condition(self, field: MetadataField, criteria: Any) -> Optional[Dict]:
        """Construye condición de filtro para un campo específico"""
        
        if field.field_type == MetadataFieldType.NUMERIC:
            if isinstance(criteria, dict) and "range" in criteria:
                return {"$gte": criteria["range"][0], "$lte": criteria["range"][1]}
            else:
                return {"$eq": float(criteria)}
                
        elif field.field_type == MetadataFieldType.CATEGORICAL:
            if isinstance(criteria, list):
                return {"$in": criteria}
            else:
                return {"$eq": str(criteria)}
                
        elif field.field_type == MetadataFieldType.BOOLEAN:
            return {"$eq": bool(criteria)}
        
        return None