from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field


class EvidenceItem(BaseModel):
    agent_name: str
    claim: str
    source: Optional[str] = None
    confidence: float = Field(default=0.5, ge=0, le=1)


class AgentResult(BaseModel):
    agent_name: str
    status: str
    findings: Dict[str, Any] = Field(default_factory=dict)
    evidence: List[EvidenceItem] = Field(default_factory=list)
    confidence: float = Field(default=0.5, ge=0, le=1)
    error_message: Optional[str] = None
    runtime_seconds: Optional[float] = None


class CIState(BaseModel):
    company_name: str
    simulate_failure: bool = False

    research_result: Optional[AgentResult] = None
    financial_result: Optional[AgentResult] = None
    competitor_result: Optional[AgentResult] = None
    news_result: Optional[AgentResult] = None
    synthesis_result: Optional[AgentResult] = None
    validation_result: Optional[AgentResult] = None

    evidence_table: List[EvidenceItem] = Field(default_factory=list)
    logs: List[str] = Field(default_factory=list)
    confidence_scores: Dict[str, float] = Field(default_factory=dict)

    draft_brief: Optional[str] = None
    final_brief: Optional[str] = None
    evaluation_scorecard: Dict[str, Any] = Field(default_factory=dict)


def create_initial_state(company_name: str, simulate_failure: bool = False) -> CIState:
    return CIState(company_name=company_name, simulate_failure=simulate_failure)