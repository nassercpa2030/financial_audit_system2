from .shared import router, templates, render_file_workspace

# Import route modules for side effects
from . import root_and_creation, settings_and_archive, pages, review

__all__ = ["router", "templates", "render_file_workspace"]
