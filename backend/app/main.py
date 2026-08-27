from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from . import models

from .routers.auth import router as auth_router
from .routers.analytics import router as analytics_router
from .routers.models import router as models_router


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="AI Usage Analytics API",
    description="Backend API for AI Usage Analytics Dashboard",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(analytics_router)
app.include_router(models_router)


@app.get("/")
def root():
    return {
        "message": "AI Usage Analytics API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }