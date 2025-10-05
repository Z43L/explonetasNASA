// Tipos de datos para exoplanetas
export interface Exoplanet {
  id: string;
  name: string;
  hostname: string;
  planetLetter?: string;
  discoveryMethod: string;
  discoveryYear: number;
  discoveryFacility: string;
  orbitalPeriod?: number; // días
  planetRadius?: number; // radios terrestres
  planetMass?: number; // masas terrestres
  equilibriumTemperature?: number; // Kelvin
  stellarRadius?: number; // radios solares
  stellarMass?: number; // masas solares
  stellarTeff?: number; // temperatura efectiva en Kelvin
  distance?: number; // parsecs
  ra?: number; // ascensión recta
  dec?: number; // declinación
  habitable?: boolean;
  planetType: 'terrestrial' | 'gas_giant' | 'ice_giant' | 'unknown';
  atmosphereType?: 'oxygen' | 'carbon_dioxide' | 'methane' | 'hydrogen' | 'unknown';
  moons?: number;
  rings?: boolean;
}

// Configuración visual del planeta
export interface PlanetVisualConfig {
  size: number;
  color: string;
  atmosphereColor?: string;
  rings?: boolean;
  moons?: number;
  texture?: string;
  rotationSpeed: number;
  orbitSpeed: number;
}

// Respuesta de la API
export interface APIResponse {
  success: boolean;
  data: Exoplanet[];
  message?: string;
  total?: number;
}

// Mensaje del chat
export interface ChatMessage {
  id: string;
  content: string;
  sender: 'user' | 'assistant';
  timestamp: Date;
  planetData?: Exoplanet;
}

// Estado de la aplicación
export interface AppState {
  currentPlanet: Exoplanet | null;
  planets: Exoplanet[];
  chatMessages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
}