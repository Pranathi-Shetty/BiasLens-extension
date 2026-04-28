"""
BiasLens Pydantic Models
Data models for API requests and responses
"""

from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime


class Candidate(BaseModel):
    name: str
    gender: str
    age: int
    college_tier: str
    experience: int
    skills: List[str]
    role: str


class Decision(BaseModel):
    outcome: str
    score: float
    confidence: float
    factors: Dict[str, Any]
    timestamp: str


class BiasAnalysisResult(BaseModel):
    candidate: Candidate
    decision: Decision
    bias_score: int
    bias_level: str
    bias_flags: List[str]
    counterfactuals: List[Dict[str, Any]]


class ExplanationResponse(BaseModel):
    explanation: str


class ReceiptResponse(BaseModel):
    download_url: str


class HealthResponse(BaseModel):
    status: str
