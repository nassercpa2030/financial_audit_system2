from __future__ import annotations

from fastapi import APIRouter
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix="/files", tags=["files"])
templates = Jinja2Templates(directory="templates")
