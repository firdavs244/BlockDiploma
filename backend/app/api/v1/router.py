"""API v1 router — aggregates all route modules."""

from fastapi import APIRouter

from app.api.v1.routes import admin, auth, diplomas, health, stats, universities, verification

router = APIRouter()

router.include_router(health.router, tags=["Health"])
router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(universities.router, prefix="/universities", tags=["Universities"])
router.include_router(diplomas.router, prefix="/diplomas", tags=["Diplomas"])
router.include_router(verification.router, prefix="/verify", tags=["Verification"])
router.include_router(stats.router, prefix="/stats", tags=["Statistics"])
router.include_router(admin.router, prefix="/admin", tags=["Admin"])
