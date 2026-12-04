import asyncio

from app.mcp_server import check_company_policy, get_company_guidelines


def test_mcp_policy_tool_returns_decision_and_next_steps() -> None:
    result = check_company_policy("production deployment", "Friday", None)
    assert result["decision"] == "warning"
    assert result["warning"]
    assert result["next_steps"]


def test_mcp_guidelines_tool_returns_matching_policy() -> None:
    result = get_company_guidelines("Friday approval")
    assert result["policies"]
    assert any("Friday" in policy["title"] for policy in result["policies"])
