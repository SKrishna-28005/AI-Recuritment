"""Candidate model and schema definitions."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class CandidateBase(BaseModel):
    """Base candidate schema."""
    name: str = Field(..., description="Candidate name")
    email: str = Field(..., description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    location: str = Field(default="", description="Current location")
    
class ExperienceEntry(BaseModel):
    """Work experience entry."""
    company: str
    position: str
    duration_years: float
    description: Optional[str] = None
    
class EducationEntry(BaseModel):
    """Education entry."""
    institution: str
    degree: str
    field: str
    graduation_year: int
    
class CandidateCreate(CandidateBase):
    """Schema for creating a candidate."""
    skills: List[str] = Field(default=[], description="List of skills")
    experience: List[ExperienceEntry] = Field(default=[], description="Work experience")
    education: List[EducationEntry] = Field(default=[], description="Education history")
    total_experience_years: float = Field(default=0.0, description="Total years of experience")
    bio: Optional[str] = Field(None, description="Professional bio")
    portfolio_url: Optional[str] = None
    github_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    
class CandidateBehavioral(BaseModel):
    """Behavioral and activity signals."""
    github_activity_score: Optional[float] = Field(0.0, description="GitHub contributions score")
    project_count: Optional[int] = Field(0, description="Number of projects")
    contribution_frequency: Optional[str] = Field("low", description="Contribution frequency")
    learning_score: Optional[float] = Field(0.0, description="Learning activity score")
    certification_count: Optional[int] = Field(0, description="Number of certifications")
    
    # New fields for Hackathon
    last_active_date: Optional[str] = Field(None, description="Last active date (YYYY-MM-DD)")
    recruiter_response_rate: Optional[float] = Field(1.0, description="Response rate to recruiters (0.0 to 1.0)")
    open_to_work_flag: Optional[bool] = Field(True, description="Is the candidate open to work?")
    profile_completeness_score: Optional[float] = Field(0.0, description="Completeness score out of 100")
    profile_views_received_30d: Optional[int] = Field(0, description="Profile views in last 30 days")
    
class CandidateResponse(CandidateCreate):
    """Full candidate response with embeddings."""
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    embeddings: Optional[List[float]] = None
    behavioral_signals: Optional[CandidateBehavioral] = None
    
    class Config:
        from_attributes = True

class CandidateInDB(CandidateResponse):
    """Database candidate model."""
    class Config:
        from_attributes = True
