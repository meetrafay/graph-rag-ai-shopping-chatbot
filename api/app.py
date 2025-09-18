from loguru import logger
from fastapi import FastAPI
from api.routes import router
from contextlib import asynccontextmanager
from utils.dependencies import ResourceContainer
from fastapi.middleware.cors import CORSMiddleware
from config.settings import (
    FAISS_INDEX_PATH,
    MAPPING_PATH,
    NEO4J_URI,
    NEO4J_USERNAME,
    NEO4J_PASSWORD,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup shared resources"""
    logger.info("Initializing resources...")
    ResourceContainer.initialize(
        index_path=FAISS_INDEX_PATH,
        mapping_path=MAPPING_PATH,
        neo4j_uri=NEO4J_URI,
        neo4j_user=NEO4J_USERNAME,
        neo4j_pass=NEO4J_PASSWORD,
    )
    logger.info("Resources initialized successfully")

    # Yield control to the app
    yield

    # Shutdown
    logger.info("Cleaning up resources...")
    ResourceContainer.cleanup()
    logger.info("Shutdown complete")


app = FastAPI(
    title="Shopping Assistant API",
    description="API for conversational shopping assistant with RAG capabilities",
    version="1.0.0",
    lifespan=lifespan, 
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router, prefix="/api/v1")
