from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from cryptography.fernet import Fernet
import os

# Initialize encryption
fernet = Fernet(os.getenv("ENCRYPTION_KEY", Fernet.generate_key()))

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    timezone = Column(String, default="UTC")
    google_access_token = Column(Text)  # Encrypted
    google_refresh_token = Column(Text)  # Encrypted
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    interviews = relationship("Interview", back_populates="user")
    metrics = relationship("Metrics", back_populates="user")
    
    def set_google_tokens(self, access_token: str, refresh_token: str):
        """Encrypt and store Google tokens"""
        self.google_access_token = fernet.encrypt(access_token.encode()).decode()
        self.google_refresh_token = fernet.encrypt(refresh_token.encode()).decode()
    
    def get_google_tokens(self):
        """Decrypt and return Google tokens"""
        if self.google_access_token and self.google_refresh_token:
            return {
                "access_token": fernet.decrypt(self.google_access_token.encode()).decode(),
                "refresh_token": fernet.decrypt(self.google_refresh_token.encode()).decode()
            }
        return None

class Interview(Base):
    __tablename__ = "interviews"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    company = Column(String, nullable=False)
    role = Column(String, nullable=False)
    interview_type = Column(String, nullable=False)  # technical, behavioral, system_design, recruiter_screen
    interview_date_time = Column(DateTime(timezone=True), nullable=False)
    location = Column(String)  # Meeting link or physical location
    source = Column(String, nullable=False)  # gmail, calendar
    status = Column(String, default="upcoming")  # upcoming, completed, cancelled
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="interviews")
    prep_kits = relationship("PrepKit", back_populates="interview")
    prep_blocks = relationship("PrepBlock", back_populates="interview")

class PrepKit(Base):
    __tablename__ = "prep_kits"
    
    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"), nullable=False)
    question_set = Column(JSON)  # Structured questions and answers
    company_brief = Column(Text)  # Company information and culture
    study_plan = Column(Text)  # Structured study plan
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    interview = relationship("Interview", back_populates="prep_kits")

class PrepBlock(Base):
    __tablename__ = "prep_blocks"
    
    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("interviews.id"), nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    calendar_event_id = Column(String)  # Google Calendar event ID
    status = Column(String, default="scheduled")  # scheduled, completed, cancelled
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    interview = relationship("Interview", back_populates="prep_blocks")

class Metrics(Base):
    __tablename__ = "metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    interview_id = Column(Integer, ForeignKey("interviews.id"))
    readiness_score = Column(Float, default=0.0)  # 0.0 to 1.0
    sessions_completed = Column(Integer, default=0)
    last_updated = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="metrics")
