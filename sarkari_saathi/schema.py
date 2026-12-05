"""Structured-output schema. Field names are language neutral; values are in the user's language."""
from typing import List, Literal

from pydantic import BaseModel, Field


class Deadline(BaseModel):
    date: str = Field(description="Exactly as printed or computed, DD/MM/YYYY")
    what: str = Field(description="What must be done by this date")
    consequence: str = Field(default="", description="Penalty or result of missing it")


class Analysis(BaseModel):
    document_type: str
    summary: str = Field(description="2-4 simple sentences: what this is and what it wants")
    urgency: Literal["urgent", "soon", "calm"]
    urgency_reason: str = ""
    amount_due: str = Field(default="", description="Exact amount with currency, or empty")
    deadlines: List[Deadline] = []
    action_steps: List[str]
    documents_needed: List[str] = []
    missing_or_unclear: List[str] = Field(
        default=[], description="Details that are cut off, unreadable or absent in the photo")
    scam_risk: Literal["low", "medium", "high"]
    scam_signs: List[str] = []
    spoken_script: str = Field(description="Natural spoken version of the full explanation for text-to-speech")
