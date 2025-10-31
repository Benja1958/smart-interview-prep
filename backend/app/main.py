from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
import os
from dotenv import load_dotenv

from app.database import get_db, engine
from app.models import Base
from app.routers import auth, interviews, sync, metrics

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Interview Prep API",
    description="AI-powered interview preparation tool with Gmail and Calendar integration",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-frontend-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(interviews.router, prefix="/interviews", tags=["interviews"])
app.include_router(sync.router, prefix="/sync", tags=["sync"])
app.include_router(metrics.router, prefix="/metrics", tags=["metrics"])

@app.get("/")
async def root():
    return {"message": "Smart Interview Prep API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
