from setuptools import setup, find_namespace_packages

setup(
    name="mcp-anything-obs",
    version="1.0.0",
    description="MCP server harness for OBS Studio — control scenes, sources, recording and streaming via MCP protocol",
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    python_requires=">=3.10",
    install_requires=["fastmcp>=2.0"],
    entry_points={
        "console_scripts": [
            "mcp-anything-obs=mcp_anything.obs.server:mcp.run",
        ],
    },
)
