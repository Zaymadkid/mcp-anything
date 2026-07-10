from setuptools import setup, find_packages

setup(
    name="mcp-anything-hub",
    version="0.1.0",
    description="Hub client for MCP-Anything — browse and install MCP server harnesses",
    packages=find_packages(include=["mcp_anything", "hub"]),
    python_requires=">=3.10",
    install_requires=["fastmcp>=2.0"],
    entry_points={
        "console_scripts": ["mcp-hub=hub.cli:main"],
    },
)
