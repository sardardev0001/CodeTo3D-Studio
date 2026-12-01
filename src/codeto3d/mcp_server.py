"""Optional read-only MCP server. Install the official MCP SDK before use.
No write or code-execution tools are exposed by this initial adapter.
"""
import os
from pathlib import Path
from .core import Studio


def main():
    from mcp.server.fastmcp import FastMCP
    root=os.environ.get('CODETO3D_HOME') or str(Path.home()/'CodeTo3D'/'Projects')
    core=Studio(root); server=FastMCP('CodeTo3D Studio (read-only)')
    @server.tool()
    def list_projects() -> list[dict]:
        """List project names, engine and revisions in the configured local workspace."""
        return core.list()
    @server.tool()
    def read_source(project_id: str) -> dict:
        """Read a single project's source and parameters."""
        p=core.get(project_id); return {k:p[k] for k in ('name','engine','code','parameters','revision')}
    @server.tool()
    def inspect_model(project_id: str, build_id: str) -> dict:
        """Read scene statistics and available validated output files."""
        return core.inspect(project_id,build_id)
    server.run(transport='stdio')
if __name__=='__main__':main()
