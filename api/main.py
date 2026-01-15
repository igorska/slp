"""FastAPI application main file."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import agent, data, conversations
from api.models import HealthResponse
from config.settings import settings


app = FastAPI(
    title="NHTSA Vehicle Defect Analysis Agent",
    description="LangChain agent for analyzing vehicle defect patterns",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(agent.router)
app.include_router(data.router)
app.include_router(conversations.router)


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check."""
    return HealthResponse(status="healthy", version="1.0.0")


@app.get("/api/health", response_model=HealthResponse)
async def health():
    """Health check endpoint."""
    return HealthResponse(status="healthy", version="1.0.0")


if __name__ == "__main__":
    import uvicorn
    from pathlib import Path
    
    # Get project root directory
    project_root = Path(__file__).parent.parent
    
    reload_dirs = None
    if settings.environment == "development":
        # Watch these directories for changes
        reload_dirs = [
            str(project_root / "api"),
            str(project_root / "agent"),
            str(project_root / "config"),
            str(project_root / "database"),
        ]
    
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.environment == "development",
        reload_dirs=reload_dirs if reload_dirs else None,
    )
