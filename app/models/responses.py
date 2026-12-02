from pydantic import BaseModel, Field

from app.models.requests import NameType


class NameCandidate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    meaning: str = Field(min_length=1, max_length=500)
    rationale: str = Field(min_length=1, max_length=500)


class CandidateBatch(BaseModel):
    candidates: list[NameCandidate]


class CandidateReview(BaseModel):
    name: str
    score: int = Field(ge=0, le=100)
    problems: list[str] = Field(default_factory=list)
    improvement: str = ""


class CritiqueReport(BaseModel):
    ready_for_delivery: bool
    batch_issues: list[str] = Field(default_factory=list)
    reviews: list[CandidateReview]


class FinalName(NameCandidate):
    score: int = Field(ge=0, le=100)
    constraint_status: str = "passed"


class NameResponse(BaseModel):
    name_type: NameType
    status: str
    iterations: int
    names: list[FinalName]
    unresolved_constraints: list[str]
    warnings: list[str]
