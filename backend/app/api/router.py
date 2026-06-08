from fastapi import APIRouter
from ..routes import auth, access, session, behavior, alerts, admin

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(access.router, prefix="/access", tags=["access"])
router.include_router(session.router, prefix="/session", tags=["session"])
router.include_router(behavior.router, prefix="/behavior", tags=["behavior"])
router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
router.include_router(admin.router, prefix="/admin", tags=["admin"])
