
from fastapi import FastAPI

from app.api.v1.router import api_router


app = FastAPI(
    title="Dengue Inspection Prioritization System API",
    version="0.1.0",
    description="Backend API for dengue inspection prioritization and planning.",
)

# Register API version 1
app.include_router(
    api_router,
    prefix="/api/v1",
)


@app.get("/api/v1/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
