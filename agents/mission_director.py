
from langchain.agents import AgentExecutor

from langchain.tools import Tool





class MissionDirector:

    def __init__(self, agents):

        self.archivist = agents['archivist']

        self.translator = agents['translator'] 

        self.detective = agents['detective']

        self.agent_executor = self._setup_agent_orchestration()

    

    def process_natural_language_query(self, query):

        """Procesa consultas en lenguaje natural y coordina la respuesta"""

        execution_plan = self._create_execution_plan(query)

        results = self._execute_plan(execution_plan)

        return self._synthesize_response(results)
