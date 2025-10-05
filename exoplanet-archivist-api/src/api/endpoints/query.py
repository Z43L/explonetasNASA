from fastapi import APIRouter, HTTPException
from src.api.models.query import NaturalLanguageQuery
from src.api.models.response import QueryResponse
from src.services.chromadb_service import query_exoplanets

router = APIRouter()

@router.post("/api/query", response_model=QueryResponse)
async def process_query(query: NaturalLanguageQuery):
    try:
        results = await query_exoplanets(query.query)
        if not results:
            raise HTTPException(status_code=404, detail="No results found")
        
        response = QueryResponse(
            query=query.query,
            analysis={
                "intent": "search_planets",
                "confidence": 0.95,  # Placeholder for actual confidence score
                "entities": {
                    "planet_type": "earth-like",  # Placeholder for actual entity extraction
                    "distance": "50 light years"  # Placeholder for actual entity extraction
                },
                "required_actions": ["search_database", "filter_results"],
                "scientific_context": "Earth-like planets are those with similar size, temperature, and potential for liquid water"
            },
            answer=f"Based on your query, I found several candidates: {results}",
            timestamp="2025-10-05T12:00:00Z"  # Placeholder for actual timestamp
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))