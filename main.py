"""
Isolated AgentOS app for testing issue #4.

Registers ONLY the confirm-team (and its members as standalone agents)
so you can test the tool confirmation routing bug in isolation.

Run:
    uv run main.py
"""

from dotenv import load_dotenv

load_dotenv()  # Load ANTHROPIC_API_KEY from repo root .env

from agno.os import AgentOS
from agno.db.sqlite import SqliteDb

from team import confirm_team, file_writer, calculator

agent_os = AgentOS(
    name="Issue4Test",
    db=SqliteDb(id="test-issue-4", db_file="tmp/agno.db"),
    agents=[file_writer, calculator],
    teams=[confirm_team],
)

app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(
        app="main:app",
        host="0.0.0.0",
        port=7777,
        reload=True,
    )
