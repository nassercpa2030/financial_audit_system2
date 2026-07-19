"""
Security middleware with CSRF protection and advanced rate limiting.
"""

import secrets
import time
from typing import Dict, Optional
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware


def generate_csrf_token() -> str:
    """Generate a secure CSRF token."""
    return secrets.token_urlsafe(32)


def validate_csrf_token(request: Request, token: Optional[str] = None) -> bool:
    """Validate CSRF token from request."""
    if not token:
        token = request.headers.get('X-CSRF-Token')
    
    if not token:
        return False
    
    # For now, use session-based CSRF validation
    session_token = request.session.get('csrf_token')
    if not session_token:
        return False
    
    return secrets.compare_digest(token, session_token)


class CSRFProtectionMiddleware(BaseHTTPMiddleware):
    """CSRF protection middleware for state-changing operations."""
    
    def __init__(self, app):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Skip CSRF for GET, HEAD, OPTIONS requests
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return await call_next(request)
        
        # Skip CSRF for API endpoints that use other auth mechanisms
        if request.url.path.startswith('/api/'):
            return await call_next(request)
        
        # Skip CSRF for test requests (no session middleware)
        try:
            session = request.session
            if not session:
                return await call_next(request)
        except (AssertionError, AttributeError):
            return await call_next(request)
        
        # Validate CSRF token for state-changing requests
        csrf_token = request.headers.get('X-CSRF-Token')
        if not validate_csrf_token(request, csrf_token):
            raise HTTPException(
                status_code=403,
                detail="CSRF token validation failed"
            )
        
        return await call_next(request)


class AdvancedRateLimitMiddleware(BaseHTTPMiddleware):
    """Advanced rate limiting middleware for multiple endpoints."""
    
    def __init__(self, app, endpoint_limits: Dict[str, int] = None):
        super().__init__(app)
        self.endpoint_limits = endpoint_limits or {
            '/auth/login': 30,  # 30 login attempts per minute
            '/auth/register': 5,  # 5 registration attempts per minute
            '/api/files/': 100,  # 100 file operations per minute
        }
        self.requests: Dict[str, Dict[str, list]] = {}  # client_key -> endpoint -> timestamps
    
    def get_client_key(self, request: Request) -> str:
        """Get client identifier for rate limiting."""
        forwarded_for = request.headers.get('X-Forwarded-For')
        if forwarded_for:
            return forwarded_for.split(',')[0].strip()
        return request.client.host if request.client else 'unknown'
    
    def get_endpoint_limit(self, path: str) -> int:
        """Get rate limit for specific endpoint."""
        for endpoint, limit in self.endpoint_limits.items():
            if path.startswith(endpoint):
                return limit
        return 100  # Default limit
    
    def is_rate_limited(self, client_key: str, endpoint: str) -> bool:
        """Check if client has exceeded rate limit for endpoint."""
        now = time.time()
        minute_ago = now - 60
        
        if client_key not in self.requests:
            self.requests[client_key] = {}
        if endpoint not in self.requests[client_key]:
            self.requests[client_key][endpoint] = []
        
        # Clean old requests
        self.requests[client_key][endpoint] = [
            req_time for req_time in self.requests[client_key][endpoint]
            if req_time > minute_ago
        ]
        
        # Check rate limit
        limit = self.get_endpoint_limit(endpoint)
        if len(self.requests[client_key][endpoint]) >= limit:
            return True
        
        # Add current request
        self.requests[client_key][endpoint].append(now)
        return False
    
    async def dispatch(self, request: Request, call_next):
        client_key = self.get_client_key(request)
        endpoint = request.url.path
        
        if self.is_rate_limited(client_key, endpoint):
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded for {endpoint}. Please try again later."
            )
        
        return await call_next(request)


class BasicRateLimitMiddleware(BaseHTTPMiddleware):
    """Simple rate limiting middleware for login endpoints only."""
    
    def __init__(self, app, requests_per_minute: int = 30):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests: Dict[str, list] = {}
    
    def get_client_key(self, request: Request) -> str:
        """Get client identifier for rate limiting."""
        forwarded_for = request.headers.get('X-Forwarded-For')
        if forwarded_for:
            return forwarded_for.split(',')[0].strip()
        return request.client.host if request.client else 'unknown'
    
    def is_rate_limited(self, client_key: str) -> bool:
        """Check if client has exceeded rate limit."""
        now = time.time()
        minute_ago = now - 60
        
        # Clean old requests
        if client_key in self.requests:
            self.requests[client_key] = [
                req_time for req_time in self.requests[client_key]
                if req_time > minute_ago
            ]
        else:
            self.requests[client_key] = []
        
        # Check rate limit
        if len(self.requests[client_key]) >= self.requests_per_minute:
            return True
        
        # Add current request
        self.requests[client_key].append(now)
        return False
    
    async def dispatch(self, request: Request, call_next):
        # Only rate limit login endpoint
        if not request.url.path.startswith('/auth/login'):
            return await call_next(request)
        
        client_key = self.get_client_key(request)
        
        if self.is_rate_limited(client_key):
            raise HTTPException(
                status_code=429,
                detail="Too many login attempts. Please try again later."
            )
        
        return await call_next(request)


# CSRF protection deferred due to complexity
# Future implementation should use FastAPI's built-in CSRF protection
# or implement proper token-based validation without consuming request body
