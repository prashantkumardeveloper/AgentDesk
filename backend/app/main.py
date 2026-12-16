"""FastAPI application factory and lifecycle setup for AgentDesk."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as api_router
from app.core.config import Settings, get_settings
from app.core.llm_provider import get_llm_provider
from app.core.logging import logger
from app.database.repository import DatabaseRepository
from app.orchestration.orchestrator import MultiAgentOrchestrator
from app.services.analytics_service import AnalyticsService
from app.services.knowledge_service import KnowledgeService
from app.tools.support_tools import SupportToolbox


def create_app(
    settings_override: Optional[Settings] = None,
    persist_demo: Optional[bool] = None,
) -> FastAPI:
    """Create and configure the AgentDesk FastAPI application."""
    settings = settings_override or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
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
        yield
        await repo.close()

    app = FastAPI(
        title=f"{settings.project_name} API",
        description=f"{settings.project_tagline} — Multi-Agent AI Orchestration, RAG Knowledge Base, and Ticket Escalation REST API.",
        version=settings.project_version,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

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
