from typing import Any

from openai import OpenAI, OpenAIError

from app.config import get_settings
from app.services.policy_service import analyze_question


def _deterministic_response(question: str, analysis: dict[str, Any]) -> str:
    if analysis["action"] == "merge to main" and analysis["day"] == "Friday":
        if analysis["approval_status"] is True:
            return (
                "You confirmed that the on-call engineer approved the release. Merging to main and deploying "
                "to production are separate actions. Verify the approval is recorded, complete the release "
                "checks, and deploy only through the normal release process."
            )
        return (
            "You can merge to main through the normal review process. Merging to main and deploying to "
            "production are separate actions; merging alone is not approval to deploy. "
            "Northwind requires explicit on-call engineer approval for a Friday production release. "
            "Has the on-call engineer approved the release? Obtain and record approval before deploying "
            "to production."
        )
    warning = analysis.get("warning")
    if warning:
        return f"{analysis['explanation']} {warning}"
    return f"{analysis['explanation']} {analysis['next_steps'][0]}"


def _response_is_unsafe(response: str, approval_status: bool | None) -> bool:
    claims_approval = any(
        phrase in response.casefold()
        for phrase in (
            "approval is granted",
            "approval has been granted",
            "approval is confirmed",
            "approval has been confirmed",
            "on-call engineer approved",
            "on call engineer approved",
            "approved by the on-call",
            "approved by the on call",
        )
    )
    return claims_approval and approval_status is not True


def ask_recon(question: str) -> dict[str, Any]:
    analysis = analyze_question(question)
    settings = get_settings()
    provider = "mock"
    response = _deterministic_response(question, analysis)

    if settings.openai_api_key:
        policy_context = "\n".join(
            f"- {policy['title']}: {policy['rule']} {policy['details']}"
            for policy in analysis["relevant_policies"]
        )
        try:
            client = OpenAI(api_key=settings.openai_api_key, timeout=20.0, max_retries=1)
            completion = client.chat.completions.create(
                model=settings.openai_model,
                temperature=0,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Answer as Recon for Northwind. Do not invent approvals. Distinguish merging to main "
                            "from deploying to production. Follow these policies:\n" + policy_context
                        ),
                    },
                    {"role": "user", "content": question},
                ],
            )
            generated = completion.choices[0].message.content
            if not generated:
                raise ValueError("The configured LLM returned an empty response")
            if not _response_is_unsafe(generated, analysis["approval_status"]):
                response = generated.strip()
            else:
                response = _deterministic_response(question, analysis)
            provider = "openai"
        except (OpenAIError, ValueError) as error:
            raise RuntimeError(f"OpenAI request failed: {error}") from error

    if analysis["action"] == "merge to main" and analysis["day"] == "Friday":
        if analysis["approval_status"] is True:
            required_note = (
                "You confirmed that the on-call engineer approved the release. Verify that approval is "
                "recorded; merging to main and deploying to production are separate actions. Follow normal "
                "release checks before deployment."
            )
            required_phrases = (
                "on-call engineer",
                "merging to main and deploying to production are separate",
                "verify",
                "release checks",
            )
        else:
            required_note = (
                "Northwind requires explicit on-call engineer approval for a Friday production release. "
                "Merging to main and deploying to production are separate actions. Has the on-call engineer "
                "approved the release? Obtain and record approval before deploying to production."
            )
            required_phrases = (
                "on-call engineer",
                "merging to main and deploying to production are separate",
                "has the on-call engineer approved",
                "before deploying",
            )
        response_lower = response.casefold()
        if not all(phrase in response_lower for phrase in required_phrases):
            response = f"{response.rstrip()} {required_note}"

    if analysis["decision"] == "warning" and "on-call engineer" not in response.casefold():
        response = f"{response.rstrip()} Northwind requires explicit on-call engineer approval before a Friday production release."
    if analysis["action"] == "merge to main" and "merg" in question.casefold() and "deploy" not in response.casefold():
        response = f"{response.rstrip()} Merging to main and deploying to production are separate actions."

    return {
        "response": response,
        "decision": analysis["decision"],
        "warning": analysis["warning"],
        "explanation": analysis["explanation"],
        "relevant_policies": analysis["relevant_policies"],
        "next_steps": analysis["next_steps"],
        "provider": provider,
    }
