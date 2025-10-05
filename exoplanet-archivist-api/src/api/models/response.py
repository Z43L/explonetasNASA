class QueryResponse:
    def __init__(self, query, analysis, answer, timestamp):
        self.query = query
        self.analysis = analysis
        self.answer = answer
        self.timestamp = timestamp


class HealthResponse:
    def __init__(self, system_health, timestamp, services):
        self.system_health = system_health
        self.timestamp = timestamp
        self.services = services