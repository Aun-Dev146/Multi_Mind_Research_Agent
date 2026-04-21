"""FastAPI application — main entry point."""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from api.routes.research import router as research_router
from api.routes.reports import router as reports_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI(
    title="ResearchMind AI",
    description="Multi-Agent Research & Reporting Platform",
    version="1.0.0",
)

# CORS — allow the Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(research_router)
app.include_router(reports_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "researchmind-ai"}
