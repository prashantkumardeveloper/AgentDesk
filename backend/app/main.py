"""FastAPI application factory and lifecycle setup for AgentDesk."""

from __future__ import annotations

import asyncio
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure backend root is on sys.path for serverless entrypoints
_BACKEND_ROOT = str(Path(__file__).resolve().parents[1])
if _BACKEND_ROOT not in sys.path:
    sys.path.insert(0, _BACKEND_ROOT)

from app.api.auth_routes import auth_router  # noqa: E402
from app.api.routes import router as api_router  # noqa: E402
from app.core.config import Settings, get_settings  # noqa: E402
from app.core.llm_provider import get_llm_provider  # noqa: E402
from app.core.logging import logger  # noqa: E402
from app.database.repository import DatabaseRepository  # noqa: E402
from app.orchestration.orchestrator import MultiAgentOrchestrator  # noqa: E402
from app.services.analytics_service import AnalyticsService  # noqa: E402
from app.services.knowledge_service import KnowledgeService  # noqa: E402
from app.tools.support_tools import SupportToolbox  # noqa: E402

_init_lock = asyncio.Lock()


async def init_app_services(
    app: FastAPI,
    settings: Settings,
    persist_demo: Optional[bool] = None,
) -> dict:
    """Initialize and cache application services on app.state (idempotent for serverless)."""
    if hasattr(app.state, "services") and app.state.services:
        return app.state.services

    async with _init_lock:
        if hasattr(app.state, "services") and app.state.services:
            return app.state.services

        repo = DatabaseRepository(settings=settings, persist_demo=persist_demo)
        await repo.initialize()

        llm = get_llm_provider(settings)
        kb = KnowledgeService(repo=repo, llm_provider=llm)
        await kb.refresh_index()

        toolbox = SupportToolbox(repo=repo, kb=kb)
        orchestrator = MultiAgentOrchestrator(repo=repo, llm=llm, toolbox=toolbox)
        analytics = AnalyticsService(repo=repo)

        app.state.services = {
            "repo": repo,
            "llm": llm,
            "kb": kb,
            "toolbox": toolbox,
            "orchestrator": orchestrator,
            "analytics": analytics,
        }
        logger.info(
            "AgentDesk API started (llm_mode=%s, db_mode=%s)",
            llm.provider_name,
            repo.db_mode,
        )
        return app.state.services


def create_app(
    settings_override: Optional[Settings] = None,
    persist_demo: Optional[bool] = None,
) -> FastAPI:
    """Create and configure the AgentDesk FastAPI application."""
    settings = settings_override or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        services = await init_app_services(app, settings, persist_demo=persist_demo)
        yield
        await services["repo"].close()

    app = FastAPI(
        title=f"{settings.project_name} API",
        description=f"{settings.project_tagline} — Multi-Agent AI Orchestration, RAG Knowledge Base, and Ticket Escalation REST API.",
        version=settings.project_version,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.state.init_services = lambda: init_app_services(app, settings, persist_demo=persist_demo)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def add_security_headers(request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        return response

    app.include_router(auth_router)
    app.include_router(api_router)

    @app.get("/", tags=["Root"])
    async def root():
        return {
            "name": settings.project_name,
            "tagline": settings.project_tagline,
            "version": settings.project_version,
            "docs": "/docs",
            "health": "/api/health",
        }

    return app


app = create_app()
