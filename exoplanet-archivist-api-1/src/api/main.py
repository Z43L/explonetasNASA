from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import query_router, health_router, search_router

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this as needed for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers for different endpoints
app.include_router(query_router, prefix="/api")
app.include_router(health_router, prefix="/api")
app.include_router(search_router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "message": "Bienvenido al Exoplanet Archivist API",
        "version": "1.0.0"
    }