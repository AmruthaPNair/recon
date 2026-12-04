import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any


DATA_DIR = Path(__file__).resolve().parents[2] / "data"


@lru_cache
def load_policies() -> list[dict[str, str]]:
    with (DATA_DIR / "northwind_policies.json").open(encoding="utf-8") as policy_file:
        policies: Any = json.load(policy_file)
    if not isinstance(policies, list) or not all(isinstance(item, dict) for item in policies):
        raise ValueError("Northwind policy data must be a JSON array of policy objects")
    return policies


def retrieve_policies(topic: str) -> list[dict[str, str]]:
    normalized_topic = topic.casefold()
    tokens = set(re.findall(r"[a-z0-9]+", normalized_topic))
    policies = load_policies()
    ranked = []
    for policy in policies:
        searchable = f"{policy['title']} {policy['topic']} {policy['rule']} {policy['details']}".casefold()
        policy_tokens = set(re.findall(r"[a-z0-9]+", searchable))
        score = len(tokens & policy_tokens)
        if score:
            ranked.append((score, policy))
    if not ranked:
        return policies
    ranked.sort(key=lambda result: result[0], reverse=True)
    return [policy for _, policy in ranked]


def _is_friday(day: str | None) -> bool:
    if day is None:
        return False
    return day.strip().casefold() in {"friday", "fri"}


def _is_production_action(action: str) -> bool:
    normalized = action.casefold().replace("-", " ").replace("_", " ")
    return any(term in normalized for term in ("production", "deploy", "release", "ship"))


def _is_main_merge(action: str) -> bool:
    normalized = action.casefold().replace("-", " ").replace("_", " ")
    return "merge" in normalized and ("main" in normalized or "branch" in normalized)


def check_policy(action: str, day: str | None, approval_status: bool | None) -> dict[str, Any]:
    """Apply the company release rules without relying on an LLM's interpretation."""
    friday = _is_friday(day)
    production_action = _is_production_action(action)
    main_merge = _is_main_merge(action)
    related = retrieve_policies("Friday production approval main merge deployment")

    if friday and production_action and approval_status is False:
        return {
            "decision": "blocked",
            "warning": "On-call approval has not been granted. Do not deploy to production.",
            "explanation": "Northwind requires explicit on-call engineer approval for Friday production releases.",
            "next_steps": [
                "Request approval from the on-call engineer.",
                "Record the approval explicitly before deployment.",
                "Keep the merge and production deployment as separate steps.",
            ],
            "relevant_policies": related,
        }

    if friday and production_action and approval_status is not True:
        missing = day is not None and approval_status is None
        return {
            "decision": "warning",
            "warning": "On-call engineer approval is required before a Friday production release.",
            "explanation": (
                "Approval status is missing; Recon cannot assume approval exists."
                if missing
                else "The day or approval status is not confirmed, so production release approval cannot be established."
            ),
            "next_steps": [
                "Confirm whether the on-call engineer explicitly approved the release.",
                "Obtain and record approval before deploying to production.",
            ],
            "relevant_policies": related,
        }

    if friday and production_action and approval_status is True:
        return {
            "decision": "allowed",
            "warning": None,
            "explanation": "You confirmed that the on-call engineer approved the Friday production release.",
            "next_steps": [
                "Verify the approval is recorded in the team's normal release channel.",
                "Follow the release checklist and deploy only after the required checks pass.",
            ],
            "relevant_policies": related,
        }

    if main_merge:
        return {
            "decision": "warning",
            "warning": "Merging to main is not the same as approval to deploy to production.",
            "explanation": (
                "A main-branch merge does not itself authorize a production deployment. "
                "If you plan to release on Friday, first confirm on-call approval."
            ),
            "next_steps": [
                "Use the normal review and merge process for main.",
                "Before any Friday production deployment, obtain and record on-call approval.",
                "Confirm the deployment plan separately from the merge.",
            ],
            "relevant_policies": related,
        }

    return {
        "decision": "allowed",
        "warning": None,
        "explanation": "No matching Northwind release restriction was identified for this action.",
        "next_steps": ["Continue to follow the team's standard review and release process."],
        "relevant_policies": retrieve_policies(action),
    }


def analyze_question(question: str) -> dict[str, Any]:
    normalized = question.casefold()
    asks_about_friday = bool(re.search(r"\b(friday|fri)\b", normalized))
    asks_about_merge = "merge" in normalized and ("main" in normalized or "branch" in normalized)
    asks_about_production = any(word in normalized for word in ("production", "deploy", "release", "ship"))
    explicit_deployment_intent = bool(re.search(r"\b(deploy|deployment|deploying|ship|shipping)\b", normalized))
    approval_status = True if re.search(r"\b(on[- ]call.{0,30}(approved|approval)|approval.{0,30}(confirmed|recorded))\b", normalized) else None
    if re.search(r"\b(not approved|hasn't approved|has not approved|approval denied)\b", normalized):
        approval_status = False

    if asks_about_friday and asks_about_merge and not explicit_deployment_intent:
        action = "merge to main"
        day = "Friday"
    elif asks_about_friday and asks_about_production:
        action = "production deployment"
        day = "Friday"
    elif asks_about_production:
        action = "production deployment"
        day = "Friday" if asks_about_friday else None
    elif asks_about_merge:
        action = "merge to main"
        day = "Friday" if asks_about_friday else None
    else:
        action = question
        day = "Friday" if asks_about_friday else None

    decision = check_policy(action, day, approval_status)
    if asks_about_friday and asks_about_merge and not explicit_deployment_intent:
        if approval_status is True:
            decision["decision"] = "allowed"
            decision["warning"] = None
            decision["explanation"] = (
                "You confirmed that the on-call engineer approved the release. A main-branch merge and "
                "production deployment remain separate actions."
            )
            decision["next_steps"] = [
                "Verify that the approval is recorded in the team's normal release channel.",
                "Complete the normal release checks before any production deployment.",
            ]
        else:
            decision["decision"] = "warning"
            decision["warning"] = "A Friday production release requires explicit on-call approval; merging to main does not grant deployment approval."
            decision["explanation"] = (
                "You can treat merging to main and deploying to production as separate actions. "
                "Northwind requires explicit on-call engineer approval for a Friday production release. "
                "Has the on-call engineer approved the release?"
            )
            decision["next_steps"] = [
                "Proceed with the normal review and merge process if the change is ready.",
                "Confirm whether the on-call engineer has explicitly approved the release.",
                "Obtain and record approval before deploying to production.",
            ]
    return {
        **decision,
        "action": action,
        "day": day,
        "approval_status": approval_status,
        "relevant_policies": retrieve_policies(question + " Friday production approval main merge"),
    }
