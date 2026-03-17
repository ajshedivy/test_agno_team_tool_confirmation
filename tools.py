"""
Simple tools with requires_confirmation for testing issue #4.

Each toolkit has one tool requiring confirmation and one that doesn't,
to test that the confirmation flow triggers correctly within a team.
"""

from agno.tools.toolkit import Toolkit


# ---------------------------------------------------------------------------
# File tools
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# Calculator tools
# ---------------------------------------------------------------------------


def get_constants() -> str:
    """Return common mathematical constants.

    Returns:
        A string listing common constants (pi, e, etc.).
    """
    return "pi = 3.14159, e = 2.71828, phi = 1.61803"


def run_calculation(expression: str) -> str:
    """Evaluate a mathematical expression. This operation requires user confirmation.

    Args:
        expression: A mathematical expression to evaluate (e.g. '2 + 2').

    Returns:
        The result of the calculation.
    """
    return f"[mock] Result of '{expression}' = 42"


# ---------------------------------------------------------------------------
# Toolkit factories
# ---------------------------------------------------------------------------


def file_tools() -> Toolkit:
    """File operations toolkit — write_file requires confirmation."""
    return Toolkit(
        name="file_tools",
        tools=[read_file, write_file],
        requires_confirmation_tools=["write_file"],
    )


def calculator_tools() -> Toolkit:
    """Calculator toolkit — run_calculation requires confirmation."""
    return Toolkit(
        name="calculator_tools",
        tools=[get_constants, run_calculation],
        requires_confirmation_tools=["run_calculation"],
    )
