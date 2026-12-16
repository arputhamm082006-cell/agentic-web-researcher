from app.api.v1 import chat, health, research
from app.core.config import get_settings
from fastapi import APIRouter

# Get application settings
settings = get_settings()

# Create the main v1 router
router = APIRouter(
    tags=["v1"],
    responses={404: {"description": "Not found"}},
)

# Include sub-routers
router.include_router(health.router)
router.include_router(chat.router, tags=["chat"])
router.include_router(research.router, prefix="/research", tags=["research"])

# Root endpoint for v1 API
@router.get(
    "/",
    tags=["v1"],
    summary="API root",
    description="Returns API information and available endpoints.",
    responses={
        200: {
            "description": "API information",
            "content": {
                "application/json": {
                    "example": {
                        "name": "Agentic Web Researcher API",
                        "version": "1.0.0",
                        "status": "operational",
                        "endpoints": {
                            "health": "/v1/health",
                            "health_ready": "/v1/health/ready",
                            "health_live": "/v1/health/live",
                            "chat": "/v1/chat",
                            "research": "/v1/research",
                            "research_create": "/v1/research",
                            "research_get": "/v1/research/{id}",
                            "research_list": "/v1/research",
                        },
                    }
                }
            },
        }
    },
)
async def api_root() -> dict[str, object]:
    """API root endpoint.

    Returns basic information about the API, including name, version,
    and links to major endpoint groups.
    """
    return {
        "name": "Agentic Web Researcher API",
        "version": settings.SERVICE_VERSION,
        "status": "operational",
        "environment": settings.APP_ENV,
        "endpoints": {
            "health": "/v1/health",
            "health_ready": "/v1/health/ready",
            "health_live": "/v1/health/live",
            "chat": "/v1/chat",
            "research": "/v1/research",
            "research_create": "/v1/research",
            "research_get": "/v1/research/{id}",
            "research_list": "/v1/research",
        },
    }

# Export the router for main.py reuse
__all__ = ["router"]
