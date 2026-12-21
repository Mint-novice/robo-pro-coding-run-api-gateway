"""Optional MCP stdio tools. No raw CDP, filesystem or device commands."""
from .live import session
from .project import ProjectError


def serve(port: int, allow_edit: bool = False):
    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:
        raise ProjectError('Use Python >=3.10 and pip install -e ".[mcp]"') from exc

    server = FastMCP("ROBO Pro Coding")

    @server.tool()
    def live_read() -> list[dict]:
        """Return rendered Blockly workspaces, including unsaved fields and XML."""
        with session(port) as call:
            return call()

    if allow_edit:
        @server.tool()
        def live_edit(workspace: str, block: str, field: str, expect: str, value: str) -> dict:
            """Change one field only if its current value still equals expect."""
            with session(port) as call:
                return call("edit", workspace=workspace, block=block, field=field,
                            expect=expect, value=value)

    server.run(transport="stdio")
