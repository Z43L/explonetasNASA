import { useState, useEffect, useRef, useCallback } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Stars, Text } from '@react-three/drei';
import { AnimatePresence } from 'framer-motion';
import type { Exoplanet, PlanetVisualConfig } from './types';
import Planet3D from './components/Planet3D';
import './App.css';

function App() {
  const [currentPlanet, setCurrentPlanet] = useState<Exoplanet | null>(null);
  const [planets, setPlanets] = useState<Exoplanet[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isTransitioning, setIsTransitioning] = useState(false);
  const [showInput, setShowInput] = useState(false);
  const [inputValue, setInputValue] = useState('');
  const inputRef = useRef<HTMLInputElement>(null);

  // Inicializar con algunos planetas de ejemplo
  useEffect(() => {
    const initialPlanets: Exoplanet[] = [
      {
        id: '1',
        name: 'TRAPPIST-1e',
        hostname: 'TRAPPIST-1',
        planetLetter: 'e',
        discoveryMethod: 'Transit',
        discoveryYear: 2017,
        discoveryFacility: 'La Silla Observatory',
        orbitalPeriod: 6.1,
        planetRadius: 0.92,
        planetMass: 0.62,
        equilibriumTemperature: 251,
        stellarRadius: 0.121,
        stellarMass: 0.089,
        distance: 12.1,
        habitable: true,
        planetType: 'terrestrial',
        atmosphereType: 'oxygen',
        moons: 0,
        rings: false
      },
      {
        id: '2',
        name: 'Kepler-452b',
        hostname: 'Kepler-452',
        planetLetter: 'b',
        discoveryMethod: 'Transit',
        discoveryYear: 2014,
        discoveryFacility: 'Kepler Space Telescope',
        orbitalPeriod: 385.0,
        planetRadius: 1.63,
        planetMass: 5.0,
        equilibriumTemperature: 265,
        stellarRadius: 1.11,
        stellarMass: 1.04,
        distance: 1402.0,
        habitable: true,
        planetType: 'terrestrial',
        atmosphereType: 'unknown',
        moons: 0,
        rings: false
      },
      {
        id: '3',
        name: 'HD 209458 b',
        hostname: 'HD 209458',
        planetLetter: 'b',
        discoveryMethod: 'Transit',
        discoveryYear: 1999,
        discoveryFacility: 'Ground-based telescopes',
        orbitalPeriod: 3.5,
        planetRadius: 1.38,
        planetMass: 0.69,
        equilibriumTemperature: 1450,
        stellarRadius: 1.2,
        stellarMass: 1.15,
        distance: 159.0,
        habitable: false,
        planetType: 'gas_giant',
        atmosphereType: 'hydrogen',
        moons: 0,
        rings: false
      }
    ];

    setPlanets(initialPlanets);
    setCurrentPlanet(initialPlanets[0]);
  }, []);

  // Función para generar configuración visual basada en características del planeta
  const generatePlanetConfig = useCallback((planet: Exoplanet): PlanetVisualConfig => {
    const baseSize = planet.planetRadius ? planet.planetRadius * 0.8 : 1;

    let color = '#8B4513'; // Default: marrón (terrestre)
    let atmosphereColor = undefined;

    switch (planet.planetType) {
      case 'terrestrial':
        color = planet.habitable ? '#4A90E2' : '#CD853F';
        atmosphereColor = planet.habitable ? '#87CEEB' : undefined;
        break;
      case 'gas_giant':
        color = '#FF6B35';
        atmosphereColor = '#FF8C42';
        break;
      case 'ice_giant':
        color = '#87CEEB';
        atmosphereColor = '#B0E0E6';
        break;
    }

    return {
      size: baseSize,
      color,
      atmosphereColor,
      rings: planet.rings || false,
      moons: planet.moons || 0,
      rotationSpeed: 0.005,
      orbitSpeed: 0.01
    };
  }, []);

  // Navegación por deslizamiento
  const nextPlanet = useCallback(() => {
    if (isTransitioning) return;
    setIsTransitioning(true);
    const nextIndex = (currentIndex + 1) % planets.length;
    setCurrentIndex(nextIndex);
    setCurrentPlanet(planets[nextIndex]);
    setTimeout(() => setIsTransitioning(false), 1000);
  }, [currentIndex, planets, isTransitioning]);

  const prevPlanet = useCallback(() => {
    if (isTransitioning) return;
    setIsTransitioning(true);
    const prevIndex = currentIndex === 0 ? planets.length - 1 : currentIndex - 1;
    setCurrentIndex(prevIndex);
    setCurrentPlanet(planets[prevIndex]);
    setTimeout(() => setIsTransitioning(false), 1000);
  }, [currentIndex, planets, isTransitioning]);

  // Manejar entrada de teclado
  useEffect(() => {
    const handleKeyPress = (e: KeyboardEvent) => {
      if (e.key === 'Enter' && !showInput) {
        setShowInput(true);
        setTimeout(() => inputRef.current?.focus(), 100);
      } else if (e.key === 'Escape' && showInput) {
        setShowInput(false);
        setInputValue('');
      } else if (e.key === 'ArrowRight') {
        nextPlanet();
      } else if (e.key === 'ArrowLeft') {
        prevPlanet();
      }
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [showInput, nextPlanet, prevPlanet]);

  // Procesar mensaje de chat
  const processMessage = useCallback(async (message: string) => {
    // Lógica simple para determinar qué planeta mostrar
    const lowerMessage = message.toLowerCase();

    let targetPlanet = planets[0]; // Default

    if (lowerMessage.includes('trappist') || lowerMessage.includes('habitable')) {
      targetPlanet = planets[0];
    } else if (lowerMessage.includes('kepler')) {
      targetPlanet = planets[1];
    } else if (lowerMessage.includes('hd') || lowerMessage.includes('gigante') || lowerMessage.includes('gas')) {
      targetPlanet = planets[2];
    }

    const planetIndex = planets.findIndex(p => p.id === targetPlanet.id);
    if (planetIndex !== -1) {
      setIsTransitioning(true);
      setCurrentIndex(planetIndex);
      setCurrentPlanet(targetPlanet);
      setTimeout(() => setIsTransitioning(false), 1000);
    }

    setShowInput(false);
    setInputValue('');
  }, [planets]);

  const handleInputSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputValue.trim()) {
      processMessage(inputValue.trim());
    }
  };

  return (
    <div className="app">
      {/* Canvas 3D que ocupa toda la pantalla */}
      <Canvas
        camera={{ position: [0, 0, 5], fov: 60 }}
        style={{ background: 'linear-gradient(135deg, #0f0f23 0%, #1a1a2e 100%)' }}
      >
        <Stars radius={300} depth={50} count={5000} factor={4} saturation={0} fade />

        {/* Planeta actual */}
        <AnimatePresence mode="wait">
          {currentPlanet && !isTransitioning && (
            <group key={currentPlanet.id}>
              <Planet3D
                planet={currentPlanet}
                config={generatePlanetConfig(currentPlanet)}
              />
            </group>
          )}
        </AnimatePresence>

        {/* Información del planeta superpuesta */}
        {currentPlanet && (
          <group position={[-2.5, 0, 0]}>
            <Text
              position={[0, 1.5, 0]}
              fontSize={0.15}
              color="#ffffff"
              anchorX="left"
            >
              {currentPlanet.name}
            </Text>
            <Text
              position={[0, 1.2, 0]}
              fontSize={0.08}
              color="#cccccc"
              anchorX="left"
            >
              {currentPlanet.hostname} {currentPlanet.planetLetter}
            </Text>
            <Text
              position={[0, 0.8, 0]}
              fontSize={0.06}
              color="#ffffff"
              anchorX="left"
            >
              Tipo: {currentPlanet.planetType === 'terrestrial' ? 'Terrestre' :
                     currentPlanet.planetType === 'gas_giant' ? 'Gigante Gaseoso' :
                     currentPlanet.planetType === 'ice_giant' ? 'Gigante Helado' : 'Desconocido'}
            </Text>
            {currentPlanet.equilibriumTemperature && (
              <Text
                position={[0, 0.6, 0]}
                fontSize={0.06}
                color="#ffffff"
                anchorX="left"
              >
                Temperatura: {Math.round(currentPlanet.equilibriumTemperature)}°C
              </Text>
            )}
            {currentPlanet.planetRadius && (
              <Text
                position={[0, 0.4, 0]}
                fontSize={0.06}
                color="#ffffff"
                anchorX="left"
              >
                Radio: {currentPlanet.planetRadius.toFixed(2)} R⊕
              </Text>
            )}
            {currentPlanet.orbitalPeriod && (
              <Text
                position={[0, 0.2, 0]}
                fontSize={0.06}
                color="#ffffff"
                anchorX="left"
              >
                Período: {currentPlanet.orbitalPeriod.toFixed(1)} días
              </Text>
            )}
            <Text
              position={[0, -0.2, 0]}
              fontSize={0.05}
              color={currentPlanet.habitable ? "#4CAF50" : "#FF9800"}
              anchorX="left"
            >
              {currentPlanet.habitable ? "Potencialmente habitable" : "No habitable"}
            </Text>
          </group>
        )}

        {/* Controles orbitales */}
        <OrbitControls
          enableZoom={true}
          enableRotate={true}
          minDistance={2}
          maxDistance={10}
          autoRotate={false}
        />
      </Canvas>

      {/* Barra de input minimalista */}
      <AnimatePresence>
        {showInput && (
          <form
            className="input-overlay"
            onSubmit={handleInputSubmit}
          >
            <input
              ref={inputRef}
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Pregunta sobre exoplanetas..."
              className="minimal-input"
              autoFocus
            />
          </form>
        )}
      </AnimatePresence>

      {/* Instrucciones */}
      <div
        className="instructions"
      >
        <div className="instructions-text">
          Presiona ENTER para buscar planetas • ← → para navegar
        </div>
      </div>
    </div>
  );
}

export default App;
