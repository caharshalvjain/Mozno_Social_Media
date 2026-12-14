"""Central place for filesystem locations used by the Mozno agents.

The workspace root defaults to the repository root (the folder that contains
``mozno_wealth_agents/``), so the app runs from any checkout on any machine.
Set ``MOZNO_WORKSPACE_DIR`` in the environment or ``.env`` to point elsewhere.
"""
import os

AGENTS_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_DIR = os.path.abspath(
    os.environ.get("MOZNO_WORKSPACE_DIR") or os.path.dirname(AGENTS_DIR)
)


def workspace_path(*parts):
    """Join ``parts`` onto the workspace root."""
    return os.path.join(WORKSPACE_DIR, *parts)
