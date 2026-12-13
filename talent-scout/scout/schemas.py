"""Pydantic models: every LLM answer and the final brief has a fixed shape."""
from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["High", "Medium", "Low"]
Outlook = Literal["Favourable", "Competitive", "Hard to fill"]


class Clarity(BaseModel):
    is_clear: bool = Field(description="True if we can search without asking anything")
    questions: list[str] = Field(default_factory=list, description="0-3 targeted questions")


class SearchPlan(BaseModel):
    country: Literal["in", "us", "gb", "ca", "au", "de", "fr", "sg", "nl", "nz", "za", "br", "pl", "it", "es", "at", "be", "ch", "mx"]
    title_variants: list[str] = Field(min_length=1, description="2-4 job titles, most exact first")
    location: str = Field(description="City or state only, without the country")
    max_days_old: int = 30
    target_postings: int = 100


class PostingTags(BaseModel):
    id: str
    relevant: bool = Field(description="Is this posting really for the requested role?")
    skills: list[str] = Field(default_factory=list, description="Skills named in the text only")


class BatchTags(BaseModel):
    postings: list[PostingTags]


class Narrative(BaseModel):
    summary: str = Field(description="2-3 sentences using only the numbers given")
    outlook: Outlook
    outlook_reason: str = Field(description="One line")


class Insight(BaseModel):
    finding: str
    confidence: Confidence
    postings_behind: int


class Recommendations(BaseModel):
    job_title: str
    salary_band: str
    lead_skills: list[str]


class RunNotes(BaseModel):
    questions_and_answers: list[dict]
    postings_analysed: int
    assumptions: list[str]


class MarketBrief(BaseModel):
    role: str
    location: str
    summary: str
    insights: list[Insight]
    recommendations: Recommendations
    hiring_outlook: Outlook
    outlook_reason: str
    run_notes: RunNotes
