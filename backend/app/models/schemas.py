from typing import Literal

from pydantic import BaseModel, Field

Decision = Literal["allowed", "warning", "blocked"]


class PolicyCheckRequest(BaseModel):
    action: str = Field(min_length=1, max_length=200)
    day: str | None = Field(default=None, max_length=30)
    approval_status: bool | None = None


class PolicyDecision(BaseModel):
    decision: Decision
    warning: str | None = None
    explanation: str
    next_steps: list[str]
    relevant_policies: list[dict[str, str]]


class AskRequest(BaseModel):
    user_question: str = Field(min_length=1, max_length=4000)


class AskResponse(BaseModel):
    response: str
    decision: Decision
    warning: str | None = None
    explanation: str
    relevant_policies: list[dict[str, str]]
    next_steps: list[str]
    provider: Literal["mock", "openai"]


class GuidelinesResponse(BaseModel):
    topic: str
    policies: list[dict[str, str]]
