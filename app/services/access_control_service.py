"""
AccessControlService — compatibility wrapper.
Actual implementation lives in app.services.access_control sub-package.
"""
from app.services.access_control import AccessControlService

__all__ = ["AccessControlService"]
