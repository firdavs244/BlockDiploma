import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import router as v1_router
from app.config import settings
from app.core.exceptions import BlockDiplomaException
from app.core.responses import error_response
from app.db.session import async_session_factory, engine
from app.middleware.audit import AuditMiddleware
from app.middleware.rate_limit import RateLimitMiddleware

import app.models  # noqa: F401 — ensure all models are registered for relationships

logger = logging.getLogger("blockdiploma")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown."""
    logger.info("BlockDiploma API starting up...")

    if settings.ENVIRONMENT == "development":
        from app.db.seed import seed_database

        async with async_session_factory() as session:
            await seed_database(session)
            await session.commit()

    yield
    logger.info("BlockDiploma API shutting down...")
    await engine.dispose()


app = FastAPI(
    title="BlockDiploma API",
    version="1.0.0",
    description="Blockchain-based diploma verification system for Uzbekistan universities",
    lifespan=lifespan,
)

# Middleware (order matters — first added = outermost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(AuditMiddleware)
app.add_middleware(RateLimitMiddleware, redis_url=settings.REDIS_URL)


@app.exception_handler(BlockDiplomaException)
async def blockdiploma_exception_handler(
    request: Request,
    exc: BlockDiplomaException,
) -> JSONResponse:
    """Handle custom BlockDiploma exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(
            code=exc.code,
            message=exc.message,
            details=exc.details,
        ),
    )


app.include_router(v1_router, prefix="/api/v1")
