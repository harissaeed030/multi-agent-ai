from typing import Any, Literal
from pydantic import BaseModel, Field

class TaskRequest(BaseModel):
    task: str = Field(min_length=3, max_length=8000)
    agents: list[str] = Field(default_factory=lambda: ["research", "analysis", "review"])
    require_approval: bool = True

class AgentResult(BaseModel):
    agent: str
    status: Literal["completed", "failed", "skipped"]
    output: str
    metadata: dict[str, Any] = Field(default_factory=dict)

class TaskResponse(BaseModel):
    task_id: str
    status: str
    plan: list[str]
    results: list[AgentResult]
    final_output: str
    approval_required: bool = True

class ApprovalRequest(BaseModel):
    approved: bool
    reason: str = Field(default="", max_length=1000)
