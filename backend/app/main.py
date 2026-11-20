import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.database import engine, Base
import app.models  # load models
from app.routers import (
    auth,
    dashboard,
    rfqs,
    products,
    customers,
    quotations,
    follow_ups,
    ai,
    settings as app_settings
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure storage paths exist
    os.makedirs(os.path.join(settings.STORAGE_PATH, "rfq_uploads"), exist_ok=True)
    os.makedirs(os.path.join(settings.STORAGE_PATH, "quotations"), exist_ok=True)
    # Create tables if not present
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="RFQFlow AI API",
    description="Backend API for RFQFlow AI by Haverkie AI — End-to-End Quotation Automation",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers under /api/v1
app.include_router(auth.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
app.include_router(rfqs.router, prefix="/api/v1")
app.include_router(products.router, prefix="/api/v1")
app.include_router(customers.router, prefix="/api/v1")
app.include_router(quotations.router, prefix="/api/v1")
app.include_router(follow_ups.router, prefix="/api/v1")
app.include_router(ai.router, prefix="/api/v1")
app.include_router(app_settings.router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "organization": settings.ORGANIZATION_NAME,
        "environment": settings.ENVIRONMENT,
        "gemini_model": settings.GEMINI_MODEL
    }
