from setuptools import setup, find_namespace_packages

setup(
    name="mcp-anything-inkscape",
    version="1.0.0",
    description="MCP server harness for Inkscape/SVG — create and edit SVG documents via MCP protocol",
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    python_requires=">=3.10",
    install_requires=["fastmcp>=2.0"],
    entry_points={
        "console_scripts": [
            "mcp-anything-inkscape=mcp_anything.inkscape.server:mcp.run",
        ],
    },
)
