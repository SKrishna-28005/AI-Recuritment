"""Ranking result model."""
from typing import Optional, List
from pydantic import BaseModel, Field

class RankingScore(BaseModel):
    """Detailed ranking scores."""
    semantic_score: float = Field(description="Score based on semantic matching")
    skills_score: float = Field(description="Score based on skills alignment")
    experience_score: float = Field(description="Score based on experience")
    behavioral_score: float = Field(description="Score based on behavioral signals")
    overall_score: float = Field(description="Overall ranking score")

class RankingResult(BaseModel):
    """Ranking result for a candidate."""
    candidate_id: int
    candidate_name: str
    job_id: int
    rank: int
    scores: RankingScore
    match_percentage: float = Field(description="Overall match percentage")
    key_matches: List[str] = Field(default=[], description="Reasons for high match")
    gaps: List[str] = Field(default=[], description="Skill/experience gaps")
    recommendation: str = Field(description="Recommendation text")

class RankingRequest(BaseModel):
    """Request to rank candidates for a job."""
    job_id: int
    candidate_ids: Optional[List[int]] = None
    limit: int = 10

class RankingResponse(BaseModel):
    """Response with ranked candidates."""
    job_id: int
    job_title: str
    total_candidates: int
    ranked_candidates: List[RankingResult]
