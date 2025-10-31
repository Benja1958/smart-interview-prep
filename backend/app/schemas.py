from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List, Dict, Any

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str
    timezone: Optional[str] = "UTC"

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Interview schemas
class InterviewBase(BaseModel):
    company: str
    role: str
    interview_type: str
    interview_date_time: datetime
    location: Optional[str] = None
    source: str

class InterviewCreate(InterviewBase):
    pass

class InterviewResponse(InterviewBase):
    id: int
    user_id: int
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Prep Kit schemas
class PrepKitBase(BaseModel):
    question_set: Optional[Dict[str, Any]] = None
    company_brief: Optional[str] = None
    study_plan: Optional[str] = None

class PrepKitCreate(PrepKitBase):
    interview_id: int

class PrepKitResponse(PrepKitBase):
    id: int
    interview_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Prep Block schemas
class PrepBlockBase(BaseModel):
    start_time: datetime
    end_time: datetime
    status: str = "scheduled"

class PrepBlockCreate(PrepBlockBase):
    interview_id: int

class PrepBlockResponse(PrepBlockBase):
    id: int
    interview_id: int
    calendar_event_id: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Metrics schemas
class MetricsBase(BaseModel):
    readiness_score: float = 0.0
    sessions_completed: int = 0

class MetricsCreate(MetricsBase):
    user_id: int
    interview_id: Optional[int] = None

class MetricsResponse(MetricsBase):
    id: int
    user_id: int
    interview_id: Optional[int] = None
    last_updated: datetime
    
    class Config:
        from_attributes = True

# Sync schemas
class SyncResponse(BaseModel):
    message: str
    interviews_found: int
    interviews_created: int

# Gmail/Calendar detection schemas
class DetectedInterview(BaseModel):
    company: str
    role: str
    interview_type: str
    interview_date_time: datetime
    location: Optional[str] = None
    source: str
    confidence: float
