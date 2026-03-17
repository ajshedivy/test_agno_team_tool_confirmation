"""
Minimal team with 2 members, each using a tool that requires confirmation.

This reproduces issue #4: when a team member pauses for tool confirmation,
os.agno.com routes the continuation to /agents/ instead of /teams/ (404).
"""

from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.team import Team
from agno.team.mode import TeamMode

from tools import calculator_tools, file_tools

# ---------------------------------------------------------------------------
# Team Members
# ---------------------------------------------------------------------------

file_writer = Agent(
    name="file-writer",
    role="File operations specialist",
    model="anthropic:claude-haiku-4-5",
    tools=[file_tools()],
    instructions=[
        "You handle file operations.",
        "Use read_file to read files and write_file to write files.",
        "write_file requires user confirmation before execution.",
    ],
    markdown=True,
)

calculator = Agent(
    name="calculator",
    role="Math and calculations specialist",
    model="anthropic:claude-haiku-4-5",
    tools=[calculator_tools()],
    instructions=[
        "You handle mathematical calculations.",
        "Use get_constants for math constants and run_calculation for expressions.",
        "run_calculation requires user confirmation before execution.",
    ],
    markdown=True,
)

# ---------------------------------------------------------------------------
# Team
# ---------------------------------------------------------------------------

confirm_team = Team(
    id="confirm-team",
    name="Confirmation Test Team",
    mode=TeamMode.coordinate,
    model="anthropic:claude-haiku-4-5",
    description="A test team with 2 members whose tools require confirmation.",
    instructions=[
        "You coordinate between a file writer and a calculator.",
        "Delegate file operations to file-writer and math to calculator.",
        "Both members have tools that require user confirmation — this is expected.",
    ],
    members=[file_writer, calculator],
    db=SqliteDb(id="test-issue-4", db_file="tmp/agno.db"),
    markdown=True,
    show_members_responses=True,
)
