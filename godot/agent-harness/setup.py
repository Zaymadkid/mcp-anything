from setuptools import setup, find_namespace_packages
setup(
    name="mcp-anything-godot",
    version="1.0.0",
    description="MCP server harness for Godot Engine — create games, scenes, nodes, GDScripts via MCP",
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    python_requires=">=3.10",
    install_requires=["fastmcp>=2.0"],
)
