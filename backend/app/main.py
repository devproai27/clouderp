"""
CloudERP API Gateway
====================
Single entry point routing to modular microservices.
Demonstrates: API Gateway pattern, CORS, structured logging, health probes.
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.middleware.logging import RequestLoggingMiddleware
from app.api import auth, products, customers, orders, dashboard, health, jobs

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Cloud-native ERP sample demonstrating microservices, caching, "
        "async queues, multi-tenancy, and cloud storage abstraction."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

# Middleware stack
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Gateway routes — each module is an independent microservice
prefix = settings.api_prefix
app.include_router(health.router)
app.include_router(auth.router, prefix=prefix)
app.include_router(products.router, prefix=prefix)
app.include_router(customers.router, prefix=prefix)
app.include_router(orders.router, prefix=prefix)
app.include_router(dashboard.router, prefix=prefix)
app.include_router(jobs.router, prefix=prefix)


@app.get("/")
def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
        "concepts": [
            "Microservices Architecture",
            "API Gateway Pattern",
            "12-Factor Configuration",
            "JWT Authentication",
            "Multi-Tenancy",
            "Redis Caching",
            "Async Job Queue",
            "Cloud Storage Abstraction",
            "Health & Readiness Probes",
            "Structured Logging",
            "Containerization (Docker)",
        ],
    }
