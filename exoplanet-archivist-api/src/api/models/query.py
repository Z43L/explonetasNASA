class NaturalLanguageQuery:
    def __init__(self, query: str, user_id: str = None):
        self.query = query
        self.user_id = user_id


class QueryResponse:
    def __init__(self, query: str, analysis: dict, answer: str, timestamp: str):
        self.query = query
        self.analysis = analysis
        self.answer = answer
        self.timestamp = timestamp