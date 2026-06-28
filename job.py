"""Job model and schema definitions."""
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class JobBase(BaseModel):
    """Base job schema with common fields."""
    title: str = Field(..., description="Job title")
    description: str = Field(..., description="Detailed job description")
    department: str = Field(default="", description="Department name")
    seniority_level: str = Field(default="Mid-level", description="Required seniority level")
    experience_years: int = Field(default=3, description="Required years of experience")
    location: str = Field(default="Remote", description="Job location")
    
class JobCreate(JobBase):
    """Schema for creating a new job."""
    required_skills: List[str] = Field(default=[], description="List of required skills")
    nice_to_have_skills: List[str] = Field(default=[], description="Nice to have skills")
    responsibilities: List[str] = Field(default=[], description="Key responsibilities")
    
class JobResponse(JobCreate):
    """Schema for job response."""
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    embeddings: Optional[List[float]] = None
    
    class Config:
        from_attributes = True

class JobInDB(JobResponse):
    """Database job model."""
    class Config:
        from_attributes = True
