"""
Ejemplo práctico de flujo de trabajo completo:
Consulta: "Encuentra planetas parecidos a TRAPPIST-1e y dime si alguno de los nuevos 
descubrimientos de esta semana es similar"
"""

from src.agents.mission_director import MissionDirector
import asyncio
import json

class ExampleWorkflow:
    """
    Demostración de flujo de trabajo completo 
    desde consulta del usuario hasta respuesta final.
"""

async def demonstrate_complete_workflow():
    """Demuestra el flujo completo de una consulta del usuario"""
    
    # 1. Usuario hace consulta
    user_query = "Encuentra planetas parecidos a TRAPPIST-1e y dime si alguno de los nuevos descubrimientos de esta semana es similar"
    
    mission_director = MissionDirector()
    
    # 2. Director de la Misión procesa la consulta
    response = await mission_director.process_user_query(user_query)
    
    print("Respuesta del sistema:")
    print(json.dumps(response, indent=2))

if __name__ == "__main__":
    asyncio.run(demonstrate_complete_workflow())