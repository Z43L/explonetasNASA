# Exoplanet Archivist API Documentation

## Overview

The Exoplanet Archivist API is a RESTful API that provides intelligent querying capabilities for exoplanet data using natural language processing and vector similarity search. The API combines NASA's exoplanet database with advanced AI-powered search capabilities.

## Base URL

```
http://localhost:8080
```

## Authentication

Currently, the API does not require authentication for basic queries. However, some advanced features may require API keys in the future.

## Endpoints

### 1. Root Endpoint

**GET** `/`

Returns basic information about the API.

**Response:**
```json
{
  "message": "Bienvenido al Exoplanet Archivist API",
  "version": "1.0.0",
  "timestamp": "2025-10-05T12:00:00Z",
  "endpoints": {
    "docs": "/docs",
    "health": "/health",
    "query": "/api/query"
  }
}
```

### 2. Health Check

**GET** `/health`

Basic health check endpoint.

**Response:**
```json
{
  "status": "ok",
  "timestamp": "2025-10-05T12:00:00Z"
}
```

### 3. System Health

**GET** `/api/health`

Comprehensive system health check including all services.

**Response:**
```json
{
  "system_health": "healthy",
  "timestamp": "2025-10-05T12:00:00Z",
  "services": {
    "vector-db-service:8000": {
      "status": "healthy"
    },
    "api-service:8080": {
      "status": "healthy"
    }
  }
}
```

### 4. System Statistics

**GET** `/api/stats`

Returns system and database statistics.

**Response:**
```json
{
  "timestamp": "2025-10-05T12:00:00Z",
  "database": {
    "total_collections": 3,
    "total_vectors": 15420
  },
  "system": {
    "python_version": "3.12",
    "platform": "darwin"
  }
}
```

### 5. Natural Language Query

**POST** `/api/query`

The main endpoint for natural language queries about exoplanets.

**Request Body:**
```json
{
  "query": "Show me Earth-like planets within 50 light years",
  "user_id": "optional_user_id"
}
```

**Parameters:**
- `query` (string, required): The natural language query
- `user_id` (string, optional): User identifier for personalization

**Response:**
```json
{
  "query": "Show me Earth-like planets within 50 light years",
  "analysis": {
    "intent": "search_planets",
    "confidence": 0.95,
    "entities": {
      "planet_type": "earth-like",
      "distance": "50 light years"
    },
    "required_actions": ["search_database", "filter_results"],
    "scientific_context": "Earth-like planets are those with similar size, temperature, and potential for liquid water"
  },
  "answer": "Based on your query for Earth-like planets within 50 light years, I found several candidates...",
  "timestamp": "2025-10-05T12:00:00Z"
}
```

**Example Queries:**
- "What are the closest habitable planets?"
- "Show me gas giants larger than Jupiter"
- "Find planets discovered in the last year"
- "Compare Kepler-186f and Proxima Centauri b"
- "What planets have been confirmed with atmospheres?"

### 6. Basic Search

**GET** `/api/search`

Basic text search for exoplanets.

**Query Parameters:**
- `q` (string, required): Search term
- `limit` (integer, optional): Maximum number of results (1-100, default: 10)
- `collection` (string, optional): Collection to search (default: "exoplanets")

**Response:**
```json
{
  "query": "Kepler",
  "results": [
    {
      "id": "Kepler-186f",
      "score": 0.95,
      "metadata": {
        "name": "Kepler-186f",
        "distance": 582,
        "planet_type": "terrestrial"
      }
    }
  ],
  "total": 1,
  "timestamp": "2025-10-05T12:00:00Z"
}
```

## Error Responses

All endpoints may return the following error responses:

**400 Bad Request:**
```json
{
  "detail": "Invalid request parameters"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Internal Server Error",
  "detail": "Detailed error message",
  "timestamp": "2025-10-05T12:00:00Z"
}
```

## Data Models

### NaturalLanguageQuery
```python
{
  "query": "string",  # Required
  "user_id": "string"  # Optional
}
```

### QueryResponse
```python
{
  "query": "string",
  "analysis": {
    "intent": "string",
    "confidence": "number",
    "entities": "object",
    "required_actions": "array",
    "scientific_context": "string"
  },
  "answer": "string",
  "timestamp": "string"
}
```

### HealthResponse
```python
{
  "system_health": "string",  # "healthy" | "unhealthy" | "unknown"
  "timestamp": "string",
  "services": "object"
}
```

## Rate Limiting

Currently, there are no rate limits implemented. This may change in production deployments.

## CORS

The API supports Cross-Origin Resource Sharing (CORS) for web applications.

## Development

### Running the API

```bash
# Using uvicorn directly
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

# Using Docker Compose
docker-compose up -d
```

### API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Dependencies

The API requires the following services to be running:
- ChromaDB (Vector Database) on port 8000
- Redis (Cache) on port 6379
- PostgreSQL (Metadata) on port 5432

## Environment Variables

Required environment variables:
- `NASA_API_KEY`: NASA API key for data ingestion
- `OPENROUTER_API_KEY`: OpenRouter API key for AI queries

## Examples

### Python Client

```python
import requests

# Natural language query
response = requests.post(
    "http://localhost:8080/api/query",
    json={
        "query": "Find rocky planets with potential for life",
        "user_id": "user123"
    }
)
print(response.json())

# Health check
response = requests.get("http://localhost:8080/api/health")
print(response.json())

# Basic search
response = requests.get("http://localhost:8080/api/search?q=TRAPPIST")
print(response.json())
```

For more comprehensive examples, see [`examples/api_usage_example.py`](../examples/api_usage_example.py).

### JavaScript Client

```javascript
// Natural language query
fetch('http://localhost:8080/api/query', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    query: 'Show me planets in the habitable zone',
    user_id: 'user123'
  })
})
.then(response => response.json())
.then(data => console.log(data));

// Health check
fetch('http://localhost:8080/api/health')
.then(response => response.json())
.then(data => console.log(data));
```

## Troubleshooting

### Common Issues

1. **Connection Refused**: Ensure all required services (ChromaDB, Redis, PostgreSQL) are running
2. **Empty Results**: Check if data ingestion has completed successfully
3. **API Key Errors**: Verify NASA_API_KEY and OPENROUTER_API_KEY are set correctly

### Logs

Check the following log files for debugging:
- `logs/mass_ingestion.log`: Data ingestion logs
- `logs/periodic_ingestion.log`: Periodic data processing logs
- Docker container logs: `docker-compose logs api-server`

## Contributing

When adding new endpoints:
1. Follow RESTful conventions
2. Add comprehensive documentation
3. Include request/response examples
4. Add proper error handling
5. Update this documentation

## Version History

- **v1.0.0**: Initial release with natural language queries and basic search
  - Natural language query processing
  - Vector similarity search
  - System health monitoring
  - Basic search endpoint