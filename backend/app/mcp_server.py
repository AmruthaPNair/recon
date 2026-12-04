from mcp.server.fastmcp import FastMCP

from app.services.llm_harness import ask_recon as run_ask_recon
from app.services.policy_service import check_policy, retrieve_policies

mcp = FastMCP("Northwind Recon")


@mcp.tool()
def check_company_policy(action: str, day: str | None = None, approval_status: bool | None = None) -> dict:
    """Check a Northwind action against release policies."""
    return check_policy(action, day, approval_status)


@mcp.tool()
def ask_recon(user_question: str) -> dict:
    """Ask Recon a question and receive a policy-aware response."""
    return run_ask_recon(user_question)


@mcp.tool()
def get_company_guidelines(topic: str) -> dict:
    """Retrieve Northwind policies relevant to a topic."""
    return {"topic": topic, "policies": retrieve_policies(topic)}


if __name__ == "__main__":
    mcp.run(transport="stdio")
