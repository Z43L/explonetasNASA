from fastapi import APIRouter, HTTPException
from src.services.postgres_service import search_exoplanets

router = APIRouter()

@router.get("/search")
async def search(q: str, limit: int = 10, collection: str = "exoplanets"):
    if not q:
        raise HTTPException(status_code=400, detail="Search term is required")
    
    results = await search_exoplanets(q, limit, collection)
    
    return {
        "query": q,
        "results": results,
        "total": len(results)
    }