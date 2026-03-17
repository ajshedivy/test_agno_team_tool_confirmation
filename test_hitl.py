"""
Test team HITL flow programmatically (no AgentOS UI needed).

Runs the confirm-team, catches the pause when a member calls a
requires_confirmation tool, confirms it, and continues the run.

Usage:
    uv run test_hitl.py
"""

from dotenv import load_dotenv

load_dotenv()

from agno.agent import Agent
from agno.team import Team
from agno.team.mode import TeamMode
from agno.tools.toolkit import Toolkit


# ── Mock tools ────────────────────────────────────────────────────────


def read_file(filename: str) -> str:
    """Read a file and return its contents.

    Args:
        filename: Name of the file to read.

    Returns:
        The file contents as a string.
    """
    return f"[mock] Contents of '{filename}': Hello, world!"


def write_file(filename: str, content: str) -> str:
    """Write content to a file. This operation requires user confirmation.

    Args:
        filename: Name of the file to write.
        content: The content to write to the file.

    Returns:
        Confirmation message.
    """
    return f"[mock] Successfully wrote {len(content)} chars to '{filename}'"


def get_constants() -> str:
    """Return common mathematical constants.

    Returns:
        A string listing common constants (pi, e, etc.).
    """
    return "pi = 3.14159, e = 2.71828, phi = 1.61803"


def run_calculation(expression: str) -> str:
    """Evaluate a mathematical expression. Requires user confirmation.

    Args:
        expression: A math expression to evaluate (e.g. '2 + 2').

    Returns:
        The result of the calculation.
    """
    return f"[mock] Result of '{expression}' = 42"


# ── Toolkits ──────────────────────────────────────────────────────────

file_tools = Toolkit(
    name="file_tools",
    tools=[read_file, write_file],
    requires_confirmation_tools=["write_file"],
)

calculator_tools = Toolkit(
    name="calculator_tools",
    tools=[get_constants, run_calculation],
    requires_confirmation_tools=["run_calculation"],
)

# ── Agents ────────────────────────────────────────────────────────────

file_writer = Agent(
    name="file-writer",
    role="File operations specialist",
    model="anthropic:claude-haiku-4-5",
    tools=[file_tools],
    instructions=[
        "You handle file operations.",
        "Use write_file to write files. It requires user confirmation.",
    ],
    markdown=True,
)

calculator = Agent(
    name="calculator",
    role="Math and calculations specialist",
    model="anthropic:claude-haiku-4-5",
    tools=[calculator_tools],
    instructions=[
        "You handle mathematical calculations.",
        "Use run_calculation for expressions. It requires user confirmation.",
    ],
    markdown=True,
)

# ── Team ──────────────────────────────────────────────────────────────

team = Team(
    name="Confirmation Test Team",
    mode=TeamMode.coordinate,
    model="anthropic:claude-haiku-4-5",
    members=[file_writer, calculator],
    instructions=[
        "Delegate file operations to file-writer and math to calculator.",
    ],
    markdown=True,
    show_members_responses=True,
)


# ── Test runner ───────────────────────────────────────────────────────


def run_hitl_test(prompt: str) -> None:
    """Run the team with a prompt that triggers confirmation, then confirm and continue."""
    print(f"\n{'='*60}")
    print(f"PROMPT: {prompt}")
    print(f"{'='*60}\n")

    response = team.run(prompt)

    if response.is_paused:
        print("[PAUSED] Run is paused for confirmation.")
        for req in response.requirements:
            if req.needs_confirmation:
                tool_name = req.tool_execution.tool_name
                tool_args = req.tool_execution.tool_args
                member = req.member_agent_name or "team-level"
                print(f"  -> Member '{member}' wants to call {tool_name}({tool_args})")
                print(f"     Confirming...")
                req.confirm()

        print("\n[CONTINUE] Resuming run after confirmation...\n")
        response = team.continue_run(response)

    print(f"\n{'─'*60}")
    print("FINAL RESPONSE:")
    print(f"{'─'*60}")
    print(response.content)
    print()


def run_reject_test(prompt: str) -> None:
    """Run the team with a prompt that triggers confirmation, then reject."""
    print(f"\n{'='*60}")
    print(f"PROMPT (reject test): {prompt}")
    print(f"{'='*60}\n")

    response = team.run(prompt)

    if response.is_paused:
        print("[PAUSED] Run is paused for confirmation.")
        for req in response.requirements:
            if req.needs_confirmation:
                tool_name = req.tool_execution.tool_name
                member = req.member_agent_name or "team-level"
                print(f"  -> Member '{member}' wants to call {tool_name}")
                print(f"     Rejecting with note...")
                req.reject(note="Operation denied for testing purposes.")

        print("\n[CONTINUE] Resuming run after rejection...\n")
        response = team.continue_run(response)

    print(f"\n{'─'*60}")
    print("FINAL RESPONSE (after rejection):")
    print(f"{'─'*60}")
    print(response.content)
    print()


if __name__ == "__main__":
    # Test 1: Trigger file-writer's write_file (confirmation -> approve)
    run_hitl_test("Write 'hello world' to a file called test.txt")

    # Test 2: Trigger calculator's run_calculation (confirmation -> approve)
    run_hitl_test("Use the run_calculation tool to compute '2 + 2'")

    # Test 3: Trigger rejection flow
    run_reject_test("Write 'secret data' to passwords.txt")
