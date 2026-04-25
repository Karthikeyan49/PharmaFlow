from fastapi import APIRouter

from app.api.v1.endpoints import auth, dashboard, history, reports, upload

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(upload.router, tags=["uploads"])
api_router.include_router(dashboard.router, tags=["dashboard"])
api_router.include_router(history.router, tags=["history"])
api_router.include_router(reports.router, tags=["reports"])
