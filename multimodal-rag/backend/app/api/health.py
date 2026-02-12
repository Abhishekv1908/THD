"""
Health check and status endpoints
"""

from fastapi import APIRouter, HTTPException
import logging
from datetime import datetime

from app.config import settings
from app.models.schemas import HealthResponse
from app.services.retriever import get_rag_retriever

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/", response_model=HealthResponse)
async def health_check():
    """
    Check API health and service status
    
    Returns:
        Health status of all services
    """
    try:
        retriever = get_rag_retriever()
        service_status = retriever.get_service_status()
        
        # Determine overall status
        all_healthy = all(
            v == "healthy" for k, v in service_status.items() 
            if k.endswith("_service")
        )
        
        response = HealthResponse(
            status="healthy" if all_healthy else "degraded",
            version=settings.APP_VERSION,
            milvus_connected=service_status.get("milvus_service") == "healthy",
            openai_configured=bool(settings.OPENAI_API_KEY),
            details=service_status
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"Service unavailable: {str(e)}"
        )


@router.get("/status")
async def detailed_status():
    """
    Get detailed system status
    
    Returns:
        Detailed status information
    """
    try:
        retriever = get_rag_retriever()
        service_status = retriever.get_service_status()
        
        status = {
            "api": {
                "name": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "environment": "production" if not settings.DEBUG else "development"
            },
            "services": service_status,
            "configuration": {
                "model": settings.OPENAI_VISION_MODEL,
                "vector_db": "Milvus",
                "embedding_model": settings.CLIP_MODEL_NAME,
                "top_k": settings.TOP_K
            },
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return status
        
    except Exception as e:
        logger.error(f"Status check failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get status: {str(e)}"
        )


@router.get("/metrics")
async def get_metrics():
    """
    Get system metrics
    (Placeholder for future implementation)
    
    Returns:
        System metrics
    """
    return {
        "message": "Metrics endpoint - to be implemented",
        "metrics": {
            "total_queries": 0,
            "average_response_time": 0,
            "total_documents": 0,
            "cache_hit_rate": 0
        }
    }