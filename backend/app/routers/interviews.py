from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models import Interview, PrepKit, PrepBlock, User
from app.schemas import InterviewResponse, PrepKitResponse, PrepBlockResponse, PrepKitCreate, PrepBlockCreate
from app.services.openai_service import OpenAIService
from app.services.calendar_service import CalendarService

router = APIRouter()

@router.get("/", response_model=List[InterviewResponse])
async def get_interviews(
    user_id: int,
    db: Session = Depends(get_db)
):
    """Get all interviews for a user"""
    interviews = db.query(Interview).filter(Interview.user_id == user_id).all()
    return interviews

@router.get("/{interview_id}", response_model=InterviewResponse)
async def get_interview(
    interview_id: int,
    db: Session = Depends(get_db)
):
    """Get specific interview details"""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    return interview

@router.post("/{interview_id}/prep", response_model=PrepKitResponse)
async def generate_prep_materials(
    interview_id: int,
    db: Session = Depends(get_db)
):
    """Generate AI-powered prep materials for an interview"""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    # Check if prep kit already exists
    existing_prep = db.query(PrepKit).filter(PrepKit.interview_id == interview_id).first()
    if existing_prep:
        return existing_prep
    
    # Generate prep materials using OpenAI
    openai_service = OpenAIService()
    prep_data = await openai_service.generate_prep_kit(
        company=interview.company,
        role=interview.role,
        interview_type=interview.interview_type
    )
    
    # Create prep kit
    prep_kit = PrepKit(
        interview_id=interview_id,
        question_set=prep_data.get("question_set"),
        company_brief=prep_data.get("company_brief"),
        study_plan=prep_data.get("study_plan")
    )
    
    db.add(prep_kit)
    db.commit()
    db.refresh(prep_kit)
    
    return prep_kit

@router.get("/{interview_id}/prep", response_model=PrepKitResponse)
async def get_prep_materials(
    interview_id: int,
    db: Session = Depends(get_db)
):
    """Get prep materials for an interview"""
    prep_kit = db.query(PrepKit).filter(PrepKit.interview_id == interview_id).first()
    if not prep_kit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prep materials not found. Generate them first."
        )
    return prep_kit

@router.post("/{interview_id}/blocks/suggest", response_model=List[PrepBlockResponse])
async def suggest_prep_blocks(
    interview_id: int,
    db: Session = Depends(get_db)
):
    """Suggest prep blocks for an interview"""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    user = db.query(User).filter(User.id == interview.user_id).first()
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
    
    # Use calendar service to suggest prep blocks
    calendar_service = CalendarService(tokens)
    suggested_blocks = await calendar_service.suggest_prep_blocks(
        interview_date=interview.interview_date_time,
        interview_type=interview.interview_type
    )
    
    return suggested_blocks

@router.post("/{interview_id}/blocks/schedule", response_model=PrepBlockResponse)
async def schedule_prep_block(
    interview_id: int,
    prep_block: PrepBlockCreate,
    db: Session = Depends(get_db)
):
    """Schedule a prep block in Google Calendar"""
    interview = db.query(Interview).filter(Interview.id == interview_id).first()
    if not interview:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Interview not found"
        )
    
    user = db.query(User).filter(User.id == interview.user_id).first()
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
    
    # Create calendar event
    calendar_service = CalendarService(tokens)
    calendar_event_id = await calendar_service.create_prep_event(
        title=f"Interview Prep - {interview.company}",
        start_time=prep_block.start_time,
        end_time=prep_block.end_time,
        description=f"Preparing for {interview.role} interview at {interview.company}"
    )
    
    # Create prep block record
    prep_block_record = PrepBlock(
        interview_id=interview_id,
        start_time=prep_block.start_time,
        end_time=prep_block.end_time,
        calendar_event_id=calendar_event_id,
        status=prep_block.status
    )
    
    db.add(prep_block_record)
    db.commit()
    db.refresh(prep_block_record)
    
    return prep_block_record

@router.get("/{interview_id}/blocks", response_model=List[PrepBlockResponse])
async def get_prep_blocks(
    interview_id: int,
    db: Session = Depends(get_db)
):
    """Get all prep blocks for an interview"""
    prep_blocks = db.query(PrepBlock).filter(PrepBlock.interview_id == interview_id).all()
    return prep_blocks
