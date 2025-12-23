from fastapi import APIRouter

from .projects import router as projects_router
from .documents import router as documents_router
from .agents import router as agents_router

api_router = APIRouter()
api_router.include_router(projects_router, prefix="/projects", tags=["projects"])
api_router.include_router(documents_router, prefix="/projects/{project_id}/documents", tags=["documents"])
api_router.include_router(agents_router, prefix="/agents", tags=["agents"])
