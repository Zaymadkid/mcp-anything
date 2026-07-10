from setuptools import setup, find_namespace_packages
setup(
    name="mcp-anything-unity",
    version="1.0.0",
    description="MCP server harness for Unity — create game projects, scenes, GameObjects, C# scripts via MCP",
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    python_requires=">=3.10",
    install_requires=["fastmcp>=2.0"],
)
