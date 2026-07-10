from setuptools import setup, find_namespace_packages

setup(
    name="mcp-anything-clihub",
    version="1.0.0",
    description=(
        "MCP server harness for CLI-Anything — bridge 50+ CLI tools "
        "from clianything.cc into MCP protocol"
    ),
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    python_requires=">=3.10",
    install_requires=["fastmcp>=2.0"],
    entry_points={
        "console_scripts": [
            "mcp-anything-clihub=mcp_anything.clihub.server:mcp.run",
        ],
    },
)
