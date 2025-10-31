from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
import re

from app.database import get_db
from app.models import Interview, User
from app.schemas import SyncResponse, DetectedInterview
from app.services.gmail_service import GmailService
from app.services.calendar_service import CalendarService

router = APIRouter()

@router.post("/gmail", response_model=SyncResponse)
async def sync_gmail(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Sync Gmail for interview emails"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get user's Google tokens
    tokens = user.get_google_tokens()
    if not tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google authentication required"
        )
    
    # Initialize Gmail service
    gmail_service = GmailService(tokens)
    
    # Scan for interview emails
    detected_interviews = await gmail_service.scan_for_interviews()
    
    interviews_created = 0
    for detected in detected_interviews:
        # Check if interview already exists
        existing = db.query(Interview).filter(
            Interview.user_id == user_id,
            Interview.company == detected.company,
            Interview.interview_date_time == detected.interview_date_time
        ).first()
        
        if not existing:
            # Create new interview
            interview = Interview(
                user_id=user_id,
                company=detected.company,
                role=detected.role,
                interview_type=detected.interview_type,
                interview_date_time=detected.interview_date_time,
                location=detected.location,
                source="gmail"
            )
            db.add(interview)
            interviews_created += 1
    
    db.commit()
    
    return SyncResponse(
        message="Gmail sync completed",
        interviews_found=len(detected_interviews),
        interviews_created=interviews_created
    )

@router.post("/calendar", response_model=SyncResponse)
async def sync_calendar(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Sync Google Calendar for interview events"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get user's Google tokens
    tokens = user.get_google_tokens()
    if not tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google authentication required"
        )
    
    # Initialize Calendar service
    calendar_service = CalendarService(tokens)
    
    # Scan for interview events
    detected_interviews = await calendar_service.scan_for_interviews()
    
    interviews_created = 0
    for detected in detected_interviews:
        # Check if interview already exists
        existing = db.query(Interview).filter(
            Interview.user_id == user_id,
            Interview.company == detected.company,
            Interview.interview_date_time == detected.interview_date_time
        ).first()
        
        if not existing:
            # Create new interview
            interview = Interview(
                user_id=user_id,
                company=detected.company,
                role=detected.role,
                interview_type=detected.interview_type,
                interview_date_time=detected.interview_date_time,
                location=detected.location,
                source="calendar"
            )
            db.add(interview)
            interviews_created += 1
    
    db.commit()
    
    return SyncResponse(
        message="Calendar sync completed",
        interviews_found=len(detected_interviews),
        interviews_created=interviews_created
    )

@router.post("/all", response_model=SyncResponse)
async def sync_all(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Sync both Gmail and Calendar"""
    # Sync Gmail
    gmail_result = await sync_gmail(user_id, db)
    
    # Sync Calendar
    calendar_result = await sync_calendar(user_id, db)
    
    return SyncResponse(
        message="Full sync completed",
        interviews_found=gmail_result.interviews_found + calendar_result.interviews_found,
        interviews_created=gmail_result.interviews_created + calendar_result.interviews_created
    )
