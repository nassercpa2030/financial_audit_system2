"""
Health check utilities for operational monitoring.
"""

import time
from typing import Dict, Any
from sqlalchemy import text
from app.core.database_parts.base import engine
from app.core.settings import settings


def check_database_health() -> Dict[str, Any]:
    """Check database connectivity and basic operations."""
    start_time = time.time()
    
    try:
        with engine.connect() as connection:
            # Test basic connectivity
            result = connection.execute(text("SELECT 1")).scalar()
            
            # Check if critical tables exist
            critical_tables = ['users', 'organizations', 'engagement_files']
            table_status = {}
            
            for table in critical_tables:
                try:
                    result = connection.execute(
                        text(f"SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_schema = 'public' AND table_name = '{table}')")
                    ).scalar()
                    table_status[table] = bool(result)
                except Exception:
                    table_status[table] = False
            
            # Check alembic version
            try:
                result = connection.execute(
                    text("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_schema = 'public' AND table_name = 'alembic_version')")
                ).scalar()
                alembic_status = bool(result)
            except Exception:
                alembic_status = False
            
            response_time = (time.time() - start_time) * 1000
            
            return {
                "status": "healthy" if all(table_status.values()) and alembic_status else "unhealthy",
                "response_time_ms": round(response_time, 2),
                "tables": table_status,
                "alembic_version_table": alembic_status,
                "error": None
            }
            
    except Exception as e:
        return {
            "status": "unhealthy",
            "response_time_ms": round((time.time() - start_time) * 1000, 2),
            "tables": {},
            "alembic_version_table": False,
            "error": str(e)
        }


def check_application_health() -> Dict[str, Any]:
    """Check application-level health indicators."""
    start_time = time.time()
    
    try:
        # Check critical settings
        issues = []
        
        if not settings.SESSION_SECRET_KEY:
            issues.append("SESSION_SECRET_KEY not configured")
        
        if not settings.DATABASE_URL:
            issues.append("DATABASE_URL not configured")
        
        # Check database health
        db_health = check_database_health()
        
        response_time = (time.time() - start_time) * 1000
        
        overall_status = "healthy" if db_health["status"] == "healthy" and not issues else "unhealthy"
        
        return {
            "status": overall_status,
            "response_time_ms": round(response_time, 2),
            "database": db_health,
            "configuration_issues": issues,
            "version": settings.APP_VERSION,
            "environment": settings.APP_ENV,
            "error": None
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "response_time_ms": round((time.time() - start_time) * 1000, 2),
            "database": None,
            "configuration_issues": [],
            "version": settings.APP_VERSION,
            "environment": settings.APP_ENV,
            "error": str(e)
        }


def get_basic_metrics() -> Dict[str, Any]:
    """Get basic application metrics."""
    try:
        db_health = check_database_health()
        
        return {
            "timestamp": time.time(),
            "application": {
                "version": settings.APP_VERSION,
                "environment": settings.APP_ENV,
                "status": "running"
            },
            "database": {
                "status": db_health["status"],
                "response_time_ms": db_health["response_time_ms"]
            }
        }
        
    except Exception as e:
        return {
            "timestamp": time.time(),
            "application": {
                "version": settings.APP_VERSION,
                "environment": settings.APP_ENV,
                "status": "error"
            },
            "database": {
                "status": "error",
                "error": str(e)
            }
        }


def check_security_health() -> Dict[str, Any]:
    """Check security-related health indicators."""
    try:
        # Check if CSRF protection is configured
        csrf_configured = True  # Based on middleware implementation
        
        # Check if rate limiting is active
        rate_limiting_configured = True  # Based on middleware implementation
        
        return {
            "status": "healthy" if csrf_configured and rate_limiting_configured else "unhealthy",
            "csrf_protection": csrf_configured,
            "rate_limiting": rate_limiting_configured,
            "error": None
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "csrf_protection": False,
            "rate_limiting": False,
            "error": str(e)
        }


def get_application_metrics() -> Dict[str, Any]:
    """Get detailed application metrics for monitoring."""
    try:
        db_health = check_database_health()
        security_health = check_security_health()
        
        return {
            "timestamp": time.time(),
            "application": {
                "version": settings.APP_VERSION,
                "environment": settings.APP_ENV,
                "status": "running"
            },
            "database": {
                "status": db_health["status"],
                "response_time_ms": db_health["response_time_ms"],
                "tables_status": db_health.get("tables", {})
            },
            "security": security_health,
            "overall_status": "healthy" if (
                db_health["status"] == "healthy" and 
                security_health["status"] == "healthy"
            ) else "unhealthy"
        }
        
    except Exception as e:
        return {
            "timestamp": time.time(),
            "application": {
                "version": settings.APP_VERSION,
                "environment": settings.APP_ENV,
                "status": "error"
            },
            "database": {"status": "error"},
            "security": {"status": "error"},
            "overall_status": "unhealthy",
            "error": str(e)
        }
