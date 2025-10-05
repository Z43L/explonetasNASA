import React from 'react';
import { motion } from 'framer-motion';
import {
  Thermometer,
  Ruler,
  Weight,
  Clock,
  MapPin,
  Calendar,
  Telescope,
  Atom,
  Moon,
  Circle
} from 'lucide-react';
import type { Exoplanet } from '../types';

interface PlanetInfoPanelProps {
  planet: Exoplanet;
}

const PlanetInfoPanel: React.FC<PlanetInfoPanelProps> = React.memo(({ planet }) => {
  const formatNumber = (num: number | undefined, decimals: number = 2): string => {
    if (num === undefined) return 'N/A';
    return num.toFixed(decimals);
  };

  const formatTemperature = (temp: number | undefined): string => {
    if (temp === undefined) return 'N/A';
    return `${Math.round(temp)}°K (${Math.round(temp - 273.15)}°C)`;
  };

  const getPlanetTypeColor = (type: string): string => {
    switch (type) {
      case 'terrestrial': return '#4A90E2';
      case 'gas_giant': return '#FF6B6B';
      case 'ice_giant': return '#87CEEB';
      default: return '#95A5A6';
    }
  };

  const getHabitableStatus = (habitable?: boolean, temp?: number): { status: string; color: string } => {
    if (habitable) return { status: 'Potencialmente habitable', color: '#4CAF50' };
    if (temp && temp >= 273 && temp <= 373) return { status: 'Temperatura moderada', color: '#FF9800' };
    if (temp && temp < 273) return { status: 'Muy frío', color: '#2196F3' };
    if (temp && temp > 373) return { status: 'Muy caliente', color: '#F44336' };
    return { status: 'Desconocido', color: '#9E9E9E' };
  };

  const habitableInfo = getHabitableStatus(planet.habitable, planet.equilibriumTemperature);

  return (
    <motion.div
      className="planet-info-panel"
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className="planet-header">
        <motion.h2
          className="planet-name"
          initial={{ scale: 0.8 }}
          animate={{ scale: 1 }}
          transition={{ delay: 0.2, type: "spring", stiffness: 200 }}
        >
          {planet.name}
        </motion.h2>

        <div className="planet-badges">
          <span
            className="planet-type-badge"
            style={{ backgroundColor: getPlanetTypeColor(planet.planetType) }}
          >
            {planet.planetType === 'terrestrial' ? 'Terrestre' :
             planet.planetType === 'gas_giant' ? 'Gigante Gaseoso' :
             planet.planetType === 'ice_giant' ? 'Gigante Helado' : 'Desconocido'}
          </span>

          <span
            className="habitable-badge"
            style={{ backgroundColor: habitableInfo.color }}
          >
            {habitableInfo.status}
          </span>
        </div>
      </div>

      <div className="planet-details">
        {/* Información básica */}
        <div className="info-section">
          <h3>Información Básica</h3>

          <div className="info-grid">
            <div className="info-item">
              <MapPin size={16} />
              <div>
                <span className="label">Estrella anfitriona</span>
                <span className="value">{planet.hostname}</span>
              </div>
            </div>

            <div className="info-item">
              <Calendar size={16} />
              <div>
                <span className="label">Año de descubrimiento</span>
                <span className="value">{planet.discoveryYear}</span>
              </div>
            </div>

            <div className="info-item">
              <Telescope size={16} />
              <div>
                <span className="label">Método de descubrimiento</span>
                <span className="value">{planet.discoveryMethod}</span>
              </div>
            </div>

            <div className="info-item">
              <MapPin size={16} />
              <div>
                <span className="label">Instalación</span>
                <span className="value">{planet.discoveryFacility}</span>
              </div>
            </div>
          </div>
        </div>

        {/* Características físicas */}
        <div className="info-section">
          <h3>Características Físicas</h3>

          <div className="info-grid">
            {planet.planetRadius && (
              <div className="info-item">
                <Ruler size={16} />
                <div>
                  <span className="label">Radio</span>
                  <span className="value">{formatNumber(planet.planetRadius)} R⊕</span>
                </div>
              </div>
            )}

            {planet.planetMass && (
              <div className="info-item">
                <Weight size={16} />
                <div>
                  <span className="label">Masa</span>
                  <span className="value">{formatNumber(planet.planetMass)} M⊕</span>
                </div>
              </div>
            )}

            {planet.orbitalPeriod && (
              <div className="info-item">
                <Clock size={16} />
                <div>
                  <span className="label">Período orbital</span>
                  <span className="value">{formatNumber(planet.orbitalPeriod)} días</span>
                </div>
              </div>
            )}

            {planet.equilibriumTemperature && (
              <div className="info-item">
                <Thermometer size={16} />
                <div>
                  <span className="label">Temperatura</span>
                  <span className="value">{formatTemperature(planet.equilibriumTemperature)}</span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Características de la estrella */}
        <div className="info-section">
          <h3>Estrella Anfitriona</h3>

          <div className="info-grid">
            {planet.stellarRadius && (
              <div className="info-item">
                <Ruler size={16} />
                <div>
                  <span className="label">Radio estelar</span>
                  <span className="value">{formatNumber(planet.stellarRadius)} R☉</span>
                </div>
              </div>
            )}

            {planet.stellarMass && (
              <div className="info-item">
                <Weight size={16} />
                <div>
                  <span className="label">Masa estelar</span>
                  <span className="value">{formatNumber(planet.stellarMass)} M☉</span>
                </div>
              </div>
            )}

            {planet.stellarTeff && (
              <div className="info-item">
                <Thermometer size={16} />
                <div>
                  <span className="label">Temperatura estelar</span>
                  <span className="value">{formatTemperature(planet.stellarTeff)}</span>
                </div>
              </div>
            )}

            {planet.distance && (
              <div className="info-item">
                <MapPin size={16} />
                <div>
                  <span className="label">Distancia</span>
                  <span className="value">{formatNumber(planet.distance)} pc</span>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Características especiales */}
        {(planet.moons || planet.rings || planet.atmosphereType) && (
          <div className="info-section">
            <h3>Características Especiales</h3>

            <div className="special-features">
              {planet.moons && planet.moons > 0 && (
                <div className="feature-item">
                  <Moon size={16} />
                  <span>{planet.moons} luna{planet.moons > 1 ? 's' : ''}</span>
                </div>
              )}

              {planet.rings && (
                <div className="feature-item">
                  <Circle size={16} />
                  <span>Tiene anillos</span>
                </div>
              )}

              {planet.atmosphereType && (
                <div className="feature-item">
                  <Atom size={16} />
                  <span>Atmósfera: {
                    planet.atmosphereType === 'oxygen' ? 'Oxígeno' :
                    planet.atmosphereType === 'carbon_dioxide' ? 'Dióxido de carbono' :
                    planet.atmosphereType === 'methane' ? 'Metano' :
                    planet.atmosphereType === 'hydrogen' ? 'Hidrógeno' :
                    'Desconocida'
                  }</span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Información adicional */}
        <div className="info-section">
          <h3>Información Adicional</h3>

          <div className="additional-info">
            <p>
              Este exoplaneta fue descubierto usando el método de {planet.discoveryMethod.toLowerCase()}
              por el telescopio/facilidad {planet.discoveryFacility}.
            </p>

            {planet.habitable && (
              <p className="habitable-note">
                🌍 Este planeta se encuentra en la zona habitable de su estrella,
                lo que significa que podría tener condiciones adecuadas para la vida líquida en su superficie.
              </p>
            )}

            {planet.planetType === 'gas_giant' && (
              <p className="gas-giant-note">
                🪐 Como gigante gaseoso, este planeta no tiene una superficie sólida
                y está compuesto principalmente de hidrógeno y helio.
              </p>
            )}
          </div>
        </div>
      </div>
    </motion.div>
  );
});

PlanetInfoPanel.displayName = 'PlanetInfoPanel';

export default PlanetInfoPanel;