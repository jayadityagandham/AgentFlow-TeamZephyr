"""
Main application file for the AgentFlow AI Backend.
Starts the FastAPI application and configures CORS, lifespan events, and routers.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as api_router
from app.tools.registry import ToolRegistry

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events for the FastAPI application."""
    # Register all tools on startup
    logger.info("Initializing Agentic AI Platform Tools...")
    ToolRegistry.register_all()
    yield
    logger.info("Shutting down AgentFlow AI Backend.")


app = FastAPI(
    title="AgentFlow AI",
    description="Agentic AI Platform for B2B Customer Discovery & Prospect Intelligence",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the API router
app.include_router(api_router, prefix="/api")


@app.get("/")
async def root():
    """Root endpoint to check platform health."""
    return {
        "name": "AgentFlow AI Platform",
        "version": "1.0.0",
        "status": "online",
        "available_tools": list(ToolRegistry.list_tools().keys())
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
