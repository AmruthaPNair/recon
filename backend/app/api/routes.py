from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    AskRequest,
    AskResponse,
    GuidelinesResponse,
    PolicyCheckRequest,
    PolicyDecision,
)
from app.services.llm_harness import ask_recon
from app.services.policy_service import check_policy, retrieve_policies

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/policy/check", response_model=PolicyDecision)
def policy_check(request: PolicyCheckRequest) -> dict:
    return check_policy(request.action, request.day, request.approval_status)


@router.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> dict:
    try:
        return ask_recon(request.user_question)
    except RuntimeError as error:
        raise HTTPException(status_code=502, detail=str(error)) from error


@router.get("/guidelines", response_model=GuidelinesResponse)
def guidelines(topic: str = "all") -> dict:
    return {"topic": topic, "policies": retrieve_policies(topic)}
