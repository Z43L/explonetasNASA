import React, { useRef, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import { Ring, Trail } from '@react-three/drei';
import * as THREE from 'three';
import type { Exoplanet, PlanetVisualConfig } from '../types';

interface Planet3DProps {
  planet: Exoplanet;
  config: PlanetVisualConfig;
}

const Planet3D: React.FC<Planet3DProps> = React.memo(({ planet, config }) => {
  const planetRef = useRef<THREE.Mesh>(null);
  const atmosphereRef = useRef<THREE.Mesh>(null);
  const ringRef = useRef<THREE.Mesh>(null);

  // Generar geometría del planeta basada en su tipo
  const planetGeometry = useMemo(() => {
    if (planet.planetType === 'gas_giant') {
      // Planetas gaseosos tienen forma más esférica pero con variaciones
      return new THREE.SphereGeometry(config.size, 64, 32);
    } else {
      // Planetas terrestres pueden tener más irregularidades
      return new THREE.SphereGeometry(config.size, 32, 16);
    }
  }, [planet.planetType, config.size]);

  // Generar material del planeta con texturas realistas
  const planetMaterial = useMemo(() => {
    if (planet.planetType === 'gas_giant') {
      // Shader avanzado para gigantes gaseosos con bandas atmosféricas realistas
      return new THREE.ShaderMaterial({
        uniforms: {
          time: { value: 0 },
          baseColor: { value: new THREE.Color(config.color) },
          secondaryColor: { value: new THREE.Color(config.atmosphereColor || '#FF8C42') },
          tertiaryColor: { value: new THREE.Color('#8B4513') },
          planetRadius: { value: config.size },
          temperature: { value: planet.equilibriumTemperature || 300 },
          rotationSpeed: { value: config.rotationSpeed }
        },
        vertexShader: `
          varying vec3 vNormal;
          varying vec3 vPosition;
          varying vec2 vUv;
          varying float vLatitude;

          void main() {
            vNormal = normalize(normalMatrix * normal);
            vPosition = position;
            vUv = uv;
            vLatitude = position.y / length(position);
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragmentShader: `
          uniform float time;
          uniform vec3 baseColor;
          uniform vec3 secondaryColor;
          uniform vec3 tertiaryColor;
          uniform float planetRadius;
          uniform float temperature;
          uniform float rotationSpeed;
          varying vec3 vNormal;
          varying vec3 vPosition;
          varying vec2 vUv;
          varying float vLatitude;

          // Función de ruido simplex mejorada
          vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
          vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
          vec4 permute(vec4 x) { return mod289(((x*34.0)+1.0)*x); }
          vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }

          float snoise(vec3 v) {
            const vec2 C = vec2(1.0/6.0, 1.0/3.0);
            const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
            vec3 i  = floor(v + dot(v, C.yyy));
            vec3 x0 =   v - i + dot(i, C.xxx);
            vec3 g = step(x0.yzx, x0.xyz);
            vec3 l = 1.0 - g;
            vec3 i1 = min(g.xyz, l.zxy);
            vec3 i2 = max(g.xyz, l.zxy);
            vec3 x1 = x0 - i1 + C.xxx;
            vec3 x2 = x0 - i2 + C.yyy;
            vec3 x3 = x0 - D.yyy;
            i = mod289(i);
            vec4 p = permute(permute(permute(
                i.z + vec4(0.0, i1.z, i2.z, 1.0))
              + i.y + vec4(0.0, i1.y, i2.y, 1.0))
              + i.x + vec4(0.0, i1.x, i2.x, 1.0));
            float n_ = 0.142857142857;
            vec3 ns = n_ * D.wyz - D.xzx;
            vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
            vec4 x_ = floor(j * ns.z);
            vec4 y_ = floor(j - 7.0 * x_);
            vec4 x = x_ *ns.x + ns.yyyy;
            vec4 y = y_ *ns.x + ns.yyyy;
            vec4 h = 1.0 - abs(x) - abs(y);
            vec4 b0 = vec4(x.xy, y.xy);
            vec4 b1 = vec4(x.zw, y.zw);
            vec4 s0 = floor(b0)*2.0 + 1.0;
            vec4 s1 = floor(b1)*2.0 + 1.0;
            vec4 sh = -step(h, vec4(0.0));
            vec4 a0 = b0.xzyw + s0.xzyw*sh.xxyy;
            vec4 a1 = b1.xzyw + s1.xzyw*sh.zzww;
            vec3 p0 = vec3(a0.xy, h.x);
            vec3 p1 = vec3(a0.zw, h.y);
            vec3 p2 = vec3(a1.xy, h.z);
            vec3 p3 = vec3(a1.zw, h.w);
            vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2, p2), dot(p3,p3)));
            p0 *= norm.x;
            p1 *= norm.y;
            p2 *= norm.z;
            p3 *= norm.w;
            vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
            m = m * m;
            return 42.0 * dot(m*m, vec4(dot(p0,x0), dot(p1,x1), dot(p2,x2), dot(p3,x3)));
          }

          void main() {
            // Coordenadas esféricas
            float latitude = asin(vLatitude);
            float longitude = atan(vPosition.z, vPosition.x) + time * rotationSpeed * 10.0;

            // Bandas zonales (características de gigantes gaseosos)
            float zonalFlow = sin(latitude * 8.0 + time * 0.2) * 0.5 + 0.5;

            // Turbulencia atmosférica
            float turbulence = snoise(vec3(longitude * 2.0, latitude * 4.0, time * 0.1)) * 0.5 + 0.5;

            // Grandes tormentas ovales (como la Gran Mancha Roja)
            float stormX = sin(time * 0.05) * 0.3;
            float stormZ = cos(time * 0.05) * 0.3;
            float stormDist = distance(vec2(longitude / 6.28, latitude / 3.14), vec2(stormX, stormZ));
            float storm = 1.0 - smoothstep(0.0, 0.2, stormDist);

            // Efectos de temperatura
            float tempFactor = clamp((temperature - 200.0) / 1200.0, 0.0, 1.0);
            vec3 hotColor = mix(baseColor, vec3(1.0, 0.3, 0.0), tempFactor);
            vec3 coldColor = mix(baseColor, vec3(0.2, 0.4, 1.0), 1.0 - tempFactor);

            // Mezcla de colores basada en latitud y turbulencia
            vec3 bandColor = mix(secondaryColor, tertiaryColor, zonalFlow);
            vec3 finalColor = mix(bandColor, hotColor, turbulence * 0.3);
            finalColor = mix(finalColor, vec3(0.8, 0.2, 0.0), storm * 0.7);

            // Efecto Fresnel para realismo
            float fresnel = pow(1.0 - abs(dot(vNormal, vec3(0.0, 0.0, 1.0))), 2.0);
            finalColor += fresnel * vec3(0.2, 0.2, 0.3);

            // Pequeñas tormentas y vórtices
            float smallStorms = snoise(vec3(longitude * 8.0, latitude * 12.0, time * 0.3)) * 0.5 + 0.5;
            finalColor = mix(finalColor, vec3(0.1, 0.1, 0.2), smallStorms * 0.2);

            gl_FragColor = vec4(finalColor, 1.0);
          }
        `
      });
    } else if (planet.planetType === 'terrestrial') {
      // Shader avanzado para planetas terrestres con superficies realistas
      return new THREE.ShaderMaterial({
        uniforms: {
          time: { value: 0 },
          baseColor: { value: new THREE.Color(config.color) },
          atmosphereColor: { value: new THREE.Color(config.atmosphereColor || '#87CEEB') },
          temperature: { value: planet.equilibriumTemperature || 300 },
          hasAtmosphere: { value: !!config.atmosphereColor },
          planetRadius: { value: config.size }
        },
        vertexShader: `
          varying vec3 vNormal;
          varying vec3 vPosition;
          varying vec2 vUv;
          varying vec3 vWorldPosition;

          void main() {
            vNormal = normalize(normalMatrix * normal);
            vPosition = position;
            vUv = uv;
            vec4 worldPos = modelMatrix * vec4(position, 1.0);
            vWorldPosition = worldPos.xyz;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragmentShader: `
          uniform float time;
          uniform vec3 baseColor;
          uniform vec3 atmosphereColor;
          uniform float temperature;
          uniform bool hasAtmosphere;
          uniform float planetRadius;
          varying vec3 vNormal;
          varying vec3 vPosition;
          varying vec2 vUv;
          varying vec3 vWorldPosition;

          // Función de ruido mejorada
          float hash(vec2 p) {
            return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
          }

          float noise(vec2 p) {
            vec2 i = floor(p);
            vec2 f = fract(p);
            vec2 u = f * f * (3.0 - 2.0 * f);
            return mix(mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
                       mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
          }

          float fbm(vec2 p) {
            float value = 0.0;
            float amplitude = 0.5;
            for (int i = 0; i < 5; i++) {
              value += amplitude * noise(p);
              p *= 2.0;
              amplitude *= 0.5;
            }
            return value;
          }

          void main() {
            vec3 normal = normalize(vNormal);
            vec2 st = vUv * 20.0; // Escala para detalles de superficie

            // Generar terreno rocoso con cráteres y montañas
            float terrain = fbm(st + time * 0.01) * 2.0 - 1.0;

            // Cráteres (zonas más oscuras y planas)
            float craters = smoothstep(0.3, 0.7, fbm(st * 3.0 + vec2(100.0, 200.0)));
            craters = pow(craters, 3.0);

            // Efectos de temperatura en la coloración
            float tempFactor = clamp((temperature - 200.0) / 800.0, 0.0, 1.0);
            vec3 hotSurface = mix(baseColor, vec3(0.8, 0.4, 0.2), tempFactor);
            vec3 coldSurface = mix(baseColor, vec3(0.4, 0.6, 0.8), 1.0 - tempFactor);

            // Mezcla de colores basada en terreno y temperatura
            vec3 surfaceColor = mix(coldSurface, hotSurface, tempFactor);
            surfaceColor = mix(surfaceColor, baseColor * 0.3, craters);

            // Detalles de superficie (rocas, polvo)
            float surfaceDetail = fbm(st * 50.0) * 0.1;
            surfaceColor += surfaceDetail * vec3(0.1, 0.1, 0.1);

            // Efecto de iluminación y sombras
            float lighting = dot(normal, normalize(vec3(1.0, 1.0, 1.0))) * 0.5 + 0.5;
            surfaceColor *= lighting;

            // Atmósfera si existe
            if (hasAtmosphere) {
              float atmosphereThickness = pow(1.0 - abs(dot(normal, vec3(0.0, 0.0, 1.0))), 2.0);
              surfaceColor = mix(surfaceColor, atmosphereColor, atmosphereThickness * 0.3);
            }

            // Efecto de distancia (atmósfera dispersa luz)
            float fresnel = pow(1.0 - abs(dot(normal, vec3(0.0, 0.0, 1.0))), 3.0);
            surfaceColor += fresnel * atmosphereColor * 0.2;

            gl_FragColor = vec4(surfaceColor, 1.0);
          }
        `
      });
    } else {
      // Material básico para otros tipos de planetas
      return new THREE.MeshPhongMaterial({
        color: config.color,
        shininess: 10,
        specular: 0x111111
      });
    }
  }, [planet.planetType, config.color, config.atmosphereColor, config.size, planet.equilibriumTemperature]);

  // Generar atmósfera realista
  const atmosphereMaterial = useMemo(() => {
    if (!config.atmosphereColor) return null;

    return new THREE.ShaderMaterial({
      uniforms: {
        atmosphereColor: { value: new THREE.Color(config.atmosphereColor) },
        planetColor: { value: new THREE.Color(config.color) },
        time: { value: 0 },
        density: { value: planet.atmosphereType === 'oxygen' ? 0.4 : planet.atmosphereType === 'carbon_dioxide' ? 0.8 : 0.6 },
        temperature: { value: planet.equilibriumTemperature || 300 }
      },
      vertexShader: `
        varying vec3 vNormal;
        varying vec3 vPosition;
        varying float vHeight;

        void main() {
          vNormal = normalize(normalMatrix * normal);
          vPosition = position;
          vHeight = length(position);
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: `
        uniform vec3 atmosphereColor;
        uniform vec3 planetColor;
        uniform float time;
        uniform float density;
        uniform float temperature;
        varying vec3 vNormal;
        varying vec3 vPosition;
        varying float vHeight;

        // Función de ruido para nubes
        float hash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }

        float noise(vec2 p) {
          vec2 i = floor(p);
          vec2 f = fract(p);
          vec2 u = f * f * (3.0 - 2.0 * f);
          return mix(mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
                     mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
        }

        float fbm(vec2 p) {
          float value = 0.0;
          float amplitude = 0.5;
          for (int i = 0; i < 4; i++) {
            value += amplitude * noise(p);
            p *= 2.0;
            amplitude *= 0.5;
          }
          return value;
        }

        void main() {
          vec3 normal = normalize(vNormal);
          vec3 viewDirection = normalize(cameraPosition - vPosition);

          // Efecto de scattering atmosférico
          float scattering = pow(1.0 - abs(dot(normal, viewDirection)), density);

          // Nubes dinámicas para atmósferas con oxígeno
          float clouds = 0.0;
          if (density < 0.6) { // Atmósferas con oxígeno tienen nubes
            vec2 cloudUV = vec2(atan(vPosition.z, vPosition.x), asin(vPosition.y / vHeight));
            cloudUV = cloudUV * 8.0 + time * 0.02;
            clouds = fbm(cloudUV) * 0.3;
          }

          // Efectos de temperatura en la atmósfera
          float tempFactor = clamp((temperature - 200.0) / 1000.0, 0.0, 1.0);
          vec3 hotAtmosphere = mix(atmosphereColor, vec3(1.0, 0.4, 0.0), tempFactor);
          vec3 coldAtmosphere = mix(atmosphereColor, vec3(0.6, 0.8, 1.0), 1.0 - tempFactor);

          vec3 finalAtmosphere = mix(coldAtmosphere, hotAtmosphere, tempFactor);
          finalAtmosphere = mix(finalAtmosphere, vec3(1.0, 1.0, 1.0), clouds);

          // Opacidad basada en densidad atmosférica
          float opacity = scattering * density;
          opacity = clamp(opacity, 0.0, 0.8);

          gl_FragColor = vec4(finalAtmosphere, opacity);
        }
      `,
      transparent: true,
      side: THREE.BackSide,
      depthWrite: false
    });
  }, [config.atmosphereColor, config.color, planet.atmosphereType, planet.equilibriumTemperature]);

    // Animación mejorada del planeta
  useFrame((state) => {
    if (planetRef.current) {
      planetRef.current.rotation.y += config.rotationSpeed;
    }

    if (atmosphereRef.current) {
      atmosphereRef.current.rotation.y += config.rotationSpeed * 0.9;
    }

    if (ringRef.current) {
      ringRef.current.rotation.z += config.rotationSpeed * 0.05;
    }

    // Actualizar uniforms de shaders
    if (planetMaterial instanceof THREE.ShaderMaterial) {
      planetMaterial.uniforms.time.value = state.clock.elapsedTime;
    }

    if (atmosphereMaterial instanceof THREE.ShaderMaterial) {
      atmosphereMaterial.uniforms.time.value = state.clock.elapsedTime;
    }

    // Actualizar uniforms de anillos
    if (ringRef.current && ringRef.current.material instanceof THREE.ShaderMaterial) {
      ringRef.current.material.uniforms.time.value = state.clock.elapsedTime;
    }
  });

  return (
    <group>
      {/* Planeta principal */}
      <mesh ref={planetRef} geometry={planetGeometry} material={planetMaterial} castShadow receiveShadow>
        {/* Efecto de trail para planetas en movimiento */}
        <Trail
          width={config.size * 2}
          length={8}
          color={config.color}
          attenuation={(t) => t * t}
        >
          <mesh geometry={planetGeometry} material={planetMaterial} />
        </Trail>
      </mesh>

      {/* Atmósfera */}
      {config.atmosphereColor && atmosphereMaterial && (
        <mesh
          ref={atmosphereRef}
          geometry={new THREE.SphereGeometry(config.size * 1.1, 32, 16)}
          material={atmosphereMaterial}
          receiveShadow
        />
      )}

      {/* Anillos realistas (si el planeta los tiene) */}
      {config.rings && (
        <Ring
          ref={ringRef}
          args={[config.size * 1.2, config.size * 2.5, 128]}
          castShadow
          receiveShadow
        >
          <shaderMaterial
            uniforms={{
              color: { value: new THREE.Color(config.color) },
              innerRadius: { value: config.size * 1.2 },
              outerRadius: { value: config.size * 2.5 },
              time: { value: 0 },
              opacity: { value: 0.8 }
            }}
            vertexShader={`
              varying vec2 vUv;
              varying vec3 vPosition;

              void main() {
                vUv = uv;
                vPosition = position;
                gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
              }
            `}
            fragmentShader={`
              uniform vec3 color;
              uniform float innerRadius;
              uniform float outerRadius;
              uniform float time;
              uniform float opacity;
              varying vec2 vUv;
              varying vec3 vPosition;

              // Ruido para textura de anillos
              float noise(vec2 p) {
                return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
              }

              void main() {
                float dist = length(vPosition.xz);
                float ringWidth = outerRadius - innerRadius;
                float ringPos = (dist - innerRadius) / ringWidth;

                // Bordes suaves de los anillos
                float alpha = 1.0 - smoothstep(0.0, 0.1, ringPos) - smoothstep(0.9, 1.0, ringPos);

                // Partículas y huecos en los anillos
                float particles = noise(vUv * 50.0 + time * 0.1) * 0.3;
                float gaps = step(0.95, noise(vUv * 20.0 + time * 0.05));

                // Efecto de inclinación
                float inclination = abs(vPosition.y) / (outerRadius * 0.1);
                alpha *= (1.0 - inclination * 0.5);

                vec3 finalColor = color;
                finalColor += particles * vec3(0.2, 0.1, 0.0);
                finalColor *= (1.0 - gaps * 0.5);

                gl_FragColor = vec4(finalColor, alpha * opacity);
              }
            `}
            transparent
            side={THREE.DoubleSide}
            depthWrite={false}
          />
        </Ring>
      )}

      {/* Lunas (si el planeta las tiene) */}
      {config.moons && config.moons > 0 && (
        <group>
          {Array.from({ length: config.moons }, (_, i) => {
            const angle = (i / (config.moons as number)) * Math.PI * 2;
            const distance = config.size * 2 + i * 0.5;
            const x = Math.cos(angle) * distance;
            const z = Math.sin(angle) * distance;

            return (
              <mesh key={i} position={[x, 0, z]}>
                <sphereGeometry args={[0.05, 8, 8]} />
                <meshBasicMaterial color="#C0C0C0" />
              </mesh>
            );
          })}
        </group>
      )}

      {/* Efectos de partículas para planetas habitables */}
      {planet.habitable && (
        <group>
          {Array.from({ length: 20 }, (_, i) => {
            const angle = (i / 20) * Math.PI * 2;
            const radius = config.size * 1.5;
            const x = Math.cos(angle) * radius;
            const z = Math.sin(angle) * radius;
            const y = (Math.random() - 0.5) * config.size * 0.5;

            return (
              <mesh key={i} position={[x, y, z]}>
                <sphereGeometry args={[0.01, 4, 4]} />
                <meshBasicMaterial
                  color="#00FF00"
                  transparent
                  opacity={0.6}
                />
              </mesh>
            );
          })}
        </group>
      )}
    </group>
  );
});

Planet3D.displayName = 'Planet3D';

export default Planet3D;