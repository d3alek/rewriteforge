"""FastAPI application with request handling and logging."""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.adapters.factory import create_llm_adapter
from app.config import settings
from app.models import (
    HealthResponse,
    MetricsResponse,
    RewriteRequest,
    RewriteResponse,
)
from app.observability.metrics import metrics
from app.services.cache import RewriteCache
from app.services.rewrite_service import RewriteService

# Configure structured logging
logging.basicConfig(
    level=settings.log_level,
    format='{"time": "%(asctime)s", "level": "%(levelname)s", "message": "%(message)s"}',
)
logger = logging.getLogger(__name__)

# Global service instances
cache = RewriteCache(max_size=settings.cache_max_size)
llm_adapter = create_llm_adapter()
rewrite_service = RewriteService(llm_adapter=llm_adapter, cache=cache)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("Starting RewriteForge service")
    yield
    logger.info("Shutting down RewriteForge service")


app = FastAPI(
    title="RewriteForge",
    description="Text rewriting service with multiple style options",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests with timing."""
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time

    logger.info(
        f'{{"method": "{request.method}", "path": "{request.url.path}", '
        f'"status": {response.status_code}, "duration": {duration:.3f}}}'
    )
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with consistent format."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"},
    )


@app.post("/v1/rewrite", response_model=RewriteResponse)
async def rewrite_text(request: RewriteRequest):
    """
    Rewrite text in the specified style.

    Args:
        request: RewriteRequest with text and optional style

    Returns:
        RewriteResponse with original and rewritten text

    Raises:
        HTTPException: 400 for validation errors, 500 for server errors
    """
    try:
        rewritten, cached = await rewrite_service.rewrite(request.text, request.style)

        logger.info(
            f'{{"endpoint": "/v1/rewrite", "style": "{request.style.value}", '
            f'"cached": {cached}, "text_length": {len(request.text)}}}'
        )

        return RewriteResponse(
            original=request.text,
            rewritten=rewritten,
            style=request.style.value,
            cached=cached,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        logger.error(f"Error rewriting text: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to rewrite text") from e


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint for container probes.

    Returns:
        HealthResponse with status "ok"
    """
    return HealthResponse(status="ok")


@app.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """
    Get observability metrics.

    Returns:
        MetricsResponse with request counts and cache statistics
    """
    all_metrics = metrics.get_all()
    return MetricsResponse(**all_metrics)
