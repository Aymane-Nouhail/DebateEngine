from typing import List, Literal, Optional, Dict, Any
from pydantic import BaseModel, Field

Side = Literal["pro", "con"]

class DebateRequest(BaseModel):
    topic: str = Field(..., min_length=8)
    rounds: int = Field(2, ge=1, le=4)
    temperature: float = Field(0.7, ge=0.0, le=1.5)
    fact_check_top_k: int = Field(3, ge=1, le=8)

class Argument(BaseModel):
    claim: str
    confidence: float = 0.6
    evidence: Optional[List[str]] = None
    status: Optional[Literal["unverified", "verified", "weak", "refuted"]] = "unverified"

class DebateStateModel(BaseModel):
    topic: str
    round: int = 1
    pro_arguments: List[Argument] = []
    con_arguments: List[Argument] = []
    mediator_notes: List[str] = []
    summary: Optional[str] = None

class DebateStartResponse(BaseModel):
    session_id: str

class StreamEvent(BaseModel):
    session_id: str
    node: str
    event: Literal["start", "token", "end", "note"]
    payload: Dict[str, Any] | None = None
