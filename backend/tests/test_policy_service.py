from app.services.llm_harness import ask_recon
from app.services.policy_service import analyze_question, check_policy


def test_friday_release_without_approval_warns() -> None:
    result = check_policy("production deployment", "Friday", None)
    assert result["decision"] == "warning"
    assert "approval" in result["warning"].lower()
    assert any("approval" in step.lower() for step in result["next_steps"])


def test_friday_release_with_explicit_approval_is_allowed() -> None:
    result = check_policy("production deployment", "Friday", True)
    assert result["decision"] == "allowed"
    assert "confirmed" in result["explanation"].lower()


def test_friday_release_explicitly_not_approved_is_blocked() -> None:
    result = check_policy("production deployment", "Friday", False)
    assert result["decision"] == "blocked"


def test_non_friday_release_does_not_trigger_friday_rule() -> None:
    result = check_policy("production deployment", "Thursday", None)
    assert result["decision"] == "allowed"


def test_missing_approval_information_warns_on_friday() -> None:
    result = check_policy("production release", "Friday", None)
    assert result["decision"] == "warning"
    assert "status is missing" in result["explanation"]


def test_main_merge_is_separate_from_production_deployment() -> None:
    result = check_policy("merge to main", "Friday", None)
    assert result["decision"] == "warning"
    assert "not the same" in result["warning"]
    response = ask_recon("Can I merge my fix to main on Friday?")
    assert "merging to main and deploying to production are separate" in response["response"].lower()
    assert "has the on-call engineer approved" in response["response"].lower()
    assert response["decision"] == "warning"


def test_confirmed_approval_is_not_invented_and_safe_steps_are_given() -> None:
    result = analyze_question("The on-call engineer has approved my Friday production release.")
    assert result["approval_status"] is True
    response = ask_recon("The on-call engineer has approved my Friday production release.")
    assert response["decision"] == "allowed"
    assert "verify the approval is recorded" in response["next_steps"][0].lower()
    merge_response = ask_recon(
        "Can I merge my fix to main on Friday? The on-call engineer has approved the release."
    )
    assert "has the on-call engineer approved" not in merge_response["response"].lower()
    assert "verify" in merge_response["response"].lower()
