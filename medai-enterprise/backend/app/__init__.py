"""MedAI backend package."""

from app.api import router as api_router
from app.core.config import settings

__all__ = ["api_router", "settings"]
