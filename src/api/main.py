"""
PM-JAY Risk Profiling Engine - FastAPI Application

Main application entry point with CORS, logging, and middleware.

Usage:
    uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

Reference: PRD Section 05 - API Specifications
"""

import time
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
import sys

from .routes import router
from .dependencies import get_service_container
from ..config import settings


# Configure logging
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)
logger.add(
    "logs/api.log",
    rotation="100 MB",
    retention="7 days",
    level="DEBUG"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    logger.info("=" * 60)
    logger.info("PM-JAY Risk Profiling Engine - Starting")
    logger.info("=" * 60)

    # Initialize services
    container = get_service_container()
    quantum_status = "available" if container.quantum_available else "unavailable"
    logger.info(f"D-Wave Quantum: {quantum_status}")
    logger.info(f"API Version: {settings.api_version}")

    yield

    # Shutdown
    logger.info("PM-JAY Risk Profiling Engine - Shutting down")


# Create FastAPI application
app = FastAPI(
    title="PM-JAY Risk Profiling Engine",
    description="""
    Hybrid Quantum-Classical Risk Profiling & Smart Audit Targeting Engine
    for PM-JAY (Ayushman Bharat) healthcare claims fraud detection.

    ## Features

    - **Claim Scoring**: Real-time fraud probability scoring with SHAP explanations
    - **Provider Risk**: Multi-component provider risk scoring
    - **Audit Optimization**: QUBO-based optimal audit selection (D-Wave CQM)
    - **Ring Discovery**: Collusion ring detection via modularity maximization (D-Wave BQM)
    - **Benchmarking**: Quantum vs classical solver comparison

    ## PRD Reference

    See PRD documents for detailed specifications:
    - Section 03: Classical ML Models
    - Section 04: Quantum Optimization
    - Section 05: API Specifications
    """,
    version=settings.api_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)


# =============================================================================
# MIDDLEWARE
# =============================================================================

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Gzip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.middleware("http")
async def log_requests(request: Request, call_next: Callable) -> Response:
    """Log all requests with timing."""
    start = time.time()
    request_id = request.headers.get("X-Request-ID", "")

    # Process request
    response = await call_next(request)

    # Calculate duration
    duration = (time.time() - start) * 1000

    # Log
    logger.info(
        f"{request.method} {request.url.path} "
        f"[status={response.status_code}] "
        f"[duration={duration:.2f}ms] "
        f"[request_id={request_id}]"
    )

    # Add timing header
    response.headers["X-Process-Time-Ms"] = str(round(duration, 2))

    return response


@app.middleware("http")
async def handle_errors(request: Request, call_next: Callable) -> Response:
    """Global error handler."""
    try:
        return await call_next(request)
    except Exception as e:
        logger.exception(f"Unhandled error: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "detail": str(e) if settings.debug else "An unexpected error occurred"
            }
        )


# =============================================================================
# ROUTES
# =============================================================================

# Include API routes
app.include_router(router, prefix="/api/v1")


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "PM-JAY Risk Profiling Engine",
        "version": settings.api_version,
        "status": "operational",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
