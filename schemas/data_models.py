from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import numpy as np

class StellarProperties(BaseModel):
    """Propiedades fundamentales de la estrella anfitriona"""
    spectral_type: str = Field(..., description="Tipo espectral de la estrella")
    stellar_mass: Optional[float] = Field(None, description="Masa estelar en masas solares")
    stellar_radius: Optional[float] = Field(None, description="Radio estelar en radios solares")
    effective_temperature: Optional[float] = Field(None, description="Temperatura efectiva en Kelvin")
    stellar_age: Optional[float] = Field(None, description="Edad estelar en años")
    metallicity: Optional[float] = Field(None, description="Metalicidad [Fe/H]")
    luminosity: Optional[float] = Field(None, description="Luminosidad estelar en luminosidades solares")
    
class OrbitalProperties(BaseModel):
    """Propiedades orbitales del exoplaneta"""
    orbital_period: float = Field(..., description="Periodo orbital en días terrestres")
    semi_major_axis: Optional[float] = Field(None, description="Semieje mayor en UA")
    eccentricity: Optional[float] = Field(0.0, description="Excentricidad orbital")
    inclination: Optional[float] = Field(None, description="Inclinación orbital en grados")
    transit_depth: Optional[float] = Field(None, description="Profundidad del tránsito en porcentaje")
    
class PlanetaryProperties(BaseModel):
    """Propiedades físicas intrínsecas del exoplaneta"""
    planetary_mass: Optional[float] = Field(None, description="Masa planetaria en masas terrestres")
    planetary_radius: float = Field(..., description="Radio planetario en radios terrestres")
    density: Optional[float] = Field(None, description="Densidad planetaria en g/cm³")
    equilibrium_temperature: Optional[float] = Field(None, description="Temperatura de equilibrio en Kelvin")
    surface_gravity: Optional[float] = Field(None, description="Gravedad superficial en m/s²")
    
class ExoplanetVector(BaseModel):
    """
    Representación completa de un exoplaneta en el espacio vectorial.
    Combina características numéricas con metadatos enriquecidos.
    """
    # Identificadores únicos
    planet_name: str = Field(..., description="Nombre oficial del exoplaneta")
    discovery_method: str = Field(..., description="Método de descubrimiento")
    discovery_year: int = Field(..., description="Año de descubrimiento")
    
    # Propiedades estructuradas
    stellar_properties: StellarProperties
    orbital_properties: OrbitalProperties
    planetary_properties: PlanetaryProperties
    
    # Metadata adicional
    data_source: str = Field(..., description="Fuente de datos original"))
    
    class Config:
        arbitrary_types_allowed = True