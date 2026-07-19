"""
Health check and monitoring endpoints.
"""

from fastapi import APIRouter
from app.core.health_checks import check_application_health, get_basic_metrics, get_application_metrics

router = APIRouter(tags=['health'])


@router.get('/health')
def health_check():
    """Basic health check endpoint."""
    return check_application_health()


@router.get('/metrics')
def metrics():
    """Basic metrics endpoint."""
    return get_basic_metrics()


@router.get('/metrics/detailed')
def detailed_metrics():
    """Detailed metrics endpoint with security health."""
    return get_application_metrics()
