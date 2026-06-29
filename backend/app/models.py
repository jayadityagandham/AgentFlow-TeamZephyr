"""
Pydantic models for the AgentFlow AI API.
"""
from typing import Optional
from pydantic import BaseModel


class ICPConfig(BaseModel):
    """Ideal Customer Profile configuration."""
    industries: list[str] = []
    employee_range: list[int] = [50, 500]
    revenue_range: list[str] = ["$5M", "$50M"]
    growth_signals: list[str] = []
    tech_signals: list[str] = []


class PersonaConfig(BaseModel):
    """Target persona configuration."""
    role: str
    titles: list[str] = []


class WorkflowCreateRequest(BaseModel):
    """Request body for creating a new workflow."""
    objective: str
    icp_config: Optional[ICPConfig] = None
    persona_config: Optional[list[PersonaConfig]] = None
    trigger_keywords: Optional[list[str]] = None


class WorkflowResponse(BaseModel):
    """Response for workflow creation."""
    workflow_id: str
    status: str
    created_at: str
    objective: str


class WorkflowDetail(BaseModel):
    """Detailed workflow response including all results."""
    workflow_id: str
    status: str
    created_at: str
    objective: str
    results: Optional[dict] = None
    agent_logs: list[dict] = []
    companies: list[dict] = []
    contacts: list[dict] = []
    summary: Optional[dict] = None
    human_approval: Optional[str] = None
    generated_emails: list[dict] = []


class AgentLogEntry(BaseModel):
    """Log entry from an agent execution."""
    agent_name: str
    status: str
    message: str
    timestamp: str
    data: Optional[dict] = None


class CompanyProfile(BaseModel):
    """Enriched company profile."""
    name: str
    industry: str = ""
    employee_count: Optional[int] = None
    estimated_revenue: str = ""
    website: str = ""
    description: str = ""
    growth_signals: list[str] = []
    tech_stack: list[str] = []
    score: float = 0.0
    source_url: str = ""


class ContactProfile(BaseModel):
    """Contact/decision-maker profile."""
    name: str
    title: str = ""
    company: str = ""
    email: str = ""
    phone: str = ""
    linkedin_url: str = ""
    persona_role: str = ""


class ApprovalRequest(BaseModel):
    """Request body for workflow approval/rejection."""
    feedback: Optional[str] = None
