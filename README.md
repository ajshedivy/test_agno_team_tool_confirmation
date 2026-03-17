# Test: Tool Confirmation Routing Bug (Issue #4)

Minimal reproduction for [ibmi-agi/ixora#4](https://github.com/ibmi-agi/ixora/issues/4) — when a team member pauses for tool confirmation, os.agno.com routes the continuation request to `/agents/` instead of `/teams/`, resulting in a 404.

## The Bug

```
POST /agents/{team-id}/runs/{run-id}/continue   ← what os.agno.com sends (404)
POST /teams/{team-id}/runs/{run-id}/continue     ← what it should send
```

When any team member uses a tool with `requires_confirmation_tools`, the run pauses for user approval. The AgentOS UI then incorrectly routes the continuation to the agents endpoint instead of the teams endpoint.

## Setup

```bash
cd test/test_issue_4
uv sync
```

Create a `.env` file in the repo root (or this directory) with your API key:

```
ANTHROPIC_API_KEY=sk-ant-...
```

No external database required — uses SQLite (`tmp/agno.db`, created automatically).

## Running

### Option 1: AgentOS UI (reproduces the bug)

Start the server:

```bash
uv run main.py
```

Then open [os.agno.com](https://os.agno.com), connect to `localhost:8001`, and send a message that triggers a confirmation tool (e.g. "Write hello world to test.txt"). When the run pauses for confirmation, the UI will route to `/agents/` and return a 404.

### Option 2: Programmatic HITL test (bypasses the bug)

This runs the team directly without AgentOS, confirming/rejecting tool calls in code:

```bash
uv run test_hitl.py
```

This runs three scenarios:
1. **Confirm flow** — triggers `write_file` (requires confirmation), auto-approves, and continues
2. **Confirm flow** — triggers `run_calculation` (requires confirmation), auto-approves, and continues
3. **Reject flow** — triggers `write_file`, rejects it, and continues

## What's in here

| File | Purpose |
|------|---------|
| `main.py` | AgentOS app entry point — registers the team and agents, serves on port 8001 |
| `team.py` | Defines `confirm_team` (coordinate mode) with two members: `file-writer` and `calculator` |
| `tools.py` | Mock toolkits — each has one tool requiring confirmation and one that doesn't |
| `test_hitl.py` | Programmatic test that exercises the confirm/reject HITL flow without AgentOS |

## Workaround

Disable `requires_confirmation_tools` on team member toolkits so runs never pause. Compensate by enforcing validation via agent instructions instead of tool confirmation.
