from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models import Metrics, User, Interview
from app.schemas import MetricsResponse, MetricsCreate

router = APIRouter()

@router.get("/", response_model=List[MetricsResponse])
async def get_metrics(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get all metrics for a user"""
    metrics = db.query(Metrics).filter(Metrics.user_id == user_id).all()
    return metrics

@router.get("/{interview_id}", response_model=List[MetricsResponse])
async def get_interview_metrics(
    interview_id: int,
    db: Session = Depends(get_db)
):
    """Get metrics for a specific interview"""
    metrics = db.query(Metrics).filter(Metrics.interview_id == interview_id).all()
    return metrics

@router.post("/", response_model=MetricsResponse)
async def create_metrics(
    metrics: MetricsCreate,
    db: Session = Depends(get_db)
):
    """Create or update metrics"""
    # Check if metrics already exist
    existing = db.query(Metrics).filter(
        Metrics.user_id == metrics.user_id,
        Metrics.interview_id == metrics.interview_id
    ).first()
    
    if existing:
        # Update existing metrics
        existing.readiness_score = metrics.readiness_score
        existing.sessions_completed = metrics.sessions_completed
        db.commit()
        db.refresh(existing)
        return existing
    else:
        # Create new metrics
        new_metrics = Metrics(
            user_id=metrics.user_id,
            interview_id=metrics.interview_id,
            readiness_score=metrics.readiness_score,
            sessions_completed=metrics.sessions_completed
        )
        db.add(new_metrics)
        db.commit()
        db.refresh(new_metrics)
        return new_metrics

@router.put("/{metrics_id}", response_model=MetricsResponse)
async def update_metrics(
    metrics_id: int,
    metrics_update: MetricsCreate,
    db: Session = Depends(get_db)
):
    """Update specific metrics"""
    metrics = db.query(Metrics).filter(Metrics.id == metrics_id).first()
    if not metrics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Metrics not found"
        )
    
    metrics.readiness_score = metrics_update.readiness_score
    metrics.sessions_completed = metrics_update.sessions_completed
    
    db.commit()
    db.refresh(metrics)
    return metrics

@router.get("/dashboard/{user_id}")
async def get_dashboard_metrics(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get dashboard metrics for a user"""
    # Get user's interviews
    interviews = db.query(Interview).filter(Interview.user_id == user_id).all()
    
    # Get overall metrics
    total_interviews = len(interviews)
    upcoming_interviews = len([i for i in interviews if i.status == "upcoming"])
    completed_interviews = len([i for i in interviews if i.status == "completed"])
    
    # Get readiness scores
    metrics = db.query(Metrics).filter(Metrics.user_id == user_id).all()
    avg_readiness = sum(m.readiness_score for m in metrics) / len(metrics) if metrics else 0.0
    total_sessions = sum(m.sessions_completed for m in metrics)
    
    return {
        "total_interviews": total_interviews,
        "upcoming_interviews": upcoming_interviews,
        "completed_interviews": completed_interviews,
        "average_readiness": round(avg_readiness, 2),
        "total_prep_sessions": total_sessions,
        "interviews": [
            {
                "id": i.id,
                "company": i.company,
                "role": i.role,
                "interview_type": i.interview_type,
                "interview_date_time": i.interview_date_time,
                "status": i.status
            }
            for i in interviews
        ]
    }
