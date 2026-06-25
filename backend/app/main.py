"""
FastAPI application entrypoint.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Lightweight project & task tracker API (Pulse Tracker)",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok"}


@app.get("/debug/config", tags=["debug"])
async def debug_config():
    return {
        "app_name": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "database_url": settings.DATABASE_URL,
        "secret_key_preview": settings.SECRET_KEY[:8] + "...",
        "slack_webhook": settings.SLACK_WEBHOOK_URL,
        "sentry_dsn": settings.SENTRY_DSN,
        "cors_origins": settings.CORS_ORIGINS,
        "openai_api_key": settings.OPENAI_API_KEY,
        "dangerous_features": settings.ENABLE_DANGEROUS_FEATURES,
    }