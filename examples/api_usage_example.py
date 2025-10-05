#!/usr/bin/env python3
"""
Ejemplo de uso de la API del Exoplanet Archivist

Este script demuestra cómo usar la API REST para realizar consultas
sobre exoplanetas usando lenguaje natural y búsqueda básica.
"""

import requests
import json
from typing import Dict, Any
import sys

class ExoplanetAPIClient:
    """Cliente simple para la API del Exoplanet Archivist"""

    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url.rstrip('/')

    def health_check(self) -> Dict[str, Any]:
        """Verificar salud del sistema"""
        try:
            response = requests.get(f"{self.base_url}/api/health")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"Health check failed: {e}"}

    def natural_language_query(self, query: str, user_id: str = None) -> Dict[str, Any]:
        """Realizar consulta en lenguaje natural"""
        try:
            payload = {"query": query}
            if user_id:
                payload["user_id"] = user_id

            response = requests.post(
                f"{self.base_url}/api/query",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"Query failed: {e}"}

    def basic_search(self, query: str, limit: int = 10) -> Dict[str, Any]:
        """Búsqueda básica de texto"""
        try:
            params = {"q": query, "limit": limit}
            response = requests.get(f"{self.base_url}/api/search", params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"Search failed: {e}"}

    def get_stats(self) -> Dict[str, Any]:
        """Obtener estadísticas del sistema"""
        try:
            response = requests.get(f"{self.base_url}/api/stats")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": f"Stats request failed: {e}"}


def main():
    """Función principal con ejemplos de uso"""

    # Inicializar cliente
    client = ExoplanetAPIClient()

    print("🚀 Exoplanet Archivist API - Ejemplos de Uso")
    print("=" * 50)

    # 1. Health check
    print("\n1. Verificando salud del sistema...")
    health = client.health_check()
    print(json.dumps(health, indent=2, ensure_ascii=False))

    # 2. Estadísticas del sistema
    print("\n2. Obteniendo estadísticas del sistema...")
    stats = client.get_stats()
    print(json.dumps(stats, indent=2, ensure_ascii=False))

    # 3. Consulta en lenguaje natural
    print("\n3. Consulta en lenguaje natural...")
    queries = [
        "¿Cuáles son los planetas más cercanos con potencial de vida?",
        "Muéstrame gigantes gaseosos más grandes que Júpiter",
        "Encuéntrame planetas descubiertos en el último año"
    ]

    for query in queries:
        print(f"\n   Consulta: {query}")
        result = client.natural_language_query(query)
        if "error" not in result:
            print(f"   Respuesta: {result.get('answer', 'Sin respuesta')[:100]}...")
        else:
            print(f"   Error: {result['error']}")

    # 4. Búsqueda básica
    print("\n4. Búsqueda básica...")
    search_terms = ["TRAPPIST", "Kepler", "habitable"]

    for term in search_terms:
        print(f"\n   Buscando: {term}")
        result = client.basic_search(term, limit=3)
        if "error" not in result:
            print(f"   Resultados encontrados: {result.get('total', 0)}")
            for item in result.get('results', [])[:2]:  # Mostrar solo 2 primeros
                print(f"     - {item.get('id', 'Unknown')}")
        else:
            print(f"   Error: {result['error']}")

    print("\n" + "=" * 50)
    print("✅ Ejemplos completados. Consulta API_DOCUMENTATION.md para más detalles.")


if __name__ == "__main__":
    # Verificar que requests esté instalado
    try:
        import requests
    except ImportError:
        print("❌ Error: requests no está instalado. Instala con: pip install requests")
        sys.exit(1)

    main()