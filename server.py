"""An MCP server that gives AI apps our meeting summaries."""

import logging
from datetime import date
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ResourceError, ToolError

SUMMARIES_FOLDER = Path(__file__).parent / "summaries"

mcp = MCPServer("Meeting Notes")
logger = logging.getLogger(__name__)


def summary_files() -> list[Path]:
    """Return the Markdown summary files, sorted by name."""
    files = sorted(SUMMARIES_FOLDER.glob("*.md"))
    if not files:
        raise ToolError(f"No meeting summaries in {SUMMARIES_FOLDER}")
    return files


@mcp.tool()
def today() -> str:
    """Return today's date, in the YYYY-MM-DD format."""
    return date.today().isoformat()


@mcp.tool()
def list_meetings() -> str:
    """List every meeting summary, with its file name and its title."""
    logger.info("Listing the meetings")
    lines = []
    for path in summary_files():
        first_line = path.read_text(encoding="utf-8").splitlines()[0]
        lines.append(f"{path.name}: {first_line.removeprefix('# ')}")
    return "\n".join(lines)


@mcp.tool()
def search_notes(keyword: str) -> str:
    """Find the first line that mentions a keyword, in each meeting summary."""
    logger.info(f"Searching the notes for '{keyword}'")
    if not keyword.strip():
        raise ToolError("The keyword is empty. Give a word to search for.")
    matches = []
    for path in summary_files():
        for line in path.read_text(encoding="utf-8").splitlines():
            if keyword.lower() in line.lower():
                matches.append(f"{path.name}: {line}")
                break
    if not matches:
        return f"No meeting summary mentions '{keyword}'."
    return "\n".join(matches)


@mcp.tool()
def open_action_items(owner: str | None = None) -> str:
    """List the action items that aren't done yet, for everyone or for one owner."""
    logger.info(f"Listing the open action items for {owner or 'everyone'}")
    items = []
    for path in summary_files():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.startswith("- [ ] "):
                continue
            task = line.removeprefix("- [ ] ")
            if owner and not task.lower().startswith(f"{owner.strip().lower()}:"):
                continue
            items.append(f"{task}, from {path.name}")
    if not items:
        return "No open action items."
    return "\n".join(items)


@mcp.resource("meetings://index")
def meeting_index() -> str:
    """The list of every meeting summary, with its file name and its title."""
    return list_meetings()


@mcp.resource("meetings://summary/{name}", mime_type="text/markdown")
def meeting_summary(name: str) -> str:
    """One meeting's Markdown, by file name, such as 2026-11-20-support-check-in.md."""
    logger.info(f"Reading the summary '{name}'")
    names = [path.name for path in summary_files()]
    if name not in names:
        raise ResourceError(f"No meeting summary named '{name}'")
    return (SUMMARIES_FOLDER / name).read_text(encoding="utf-8")


@mcp.prompt()
def weekly_update(owner: str) -> str:
    """Write a weekly update of one person's open action items."""
    return (
        f"Write a short weekly update for {owner}. "
        f"First, call the open_action_items tool with the owner {owner}. "
        "Then list each open item with its due date and its meeting, soonest first, "
        "with the items that have no due date at the end. "
        "Use only the items that the tool returns."
    )


if __name__ == "__main__":
    mcp.run()
