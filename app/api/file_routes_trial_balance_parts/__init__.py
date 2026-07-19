from .shared import router

# Import route modules for side effects
from . import versions, upload_and_structure, mapping, manual_rows

__all__ = ["router"]
