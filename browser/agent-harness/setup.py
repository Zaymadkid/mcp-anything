from setuptools import setup, find_namespace_packages

setup(
    name="mcp-anything-browser",
    version="1.0.0",
    description="MCP server harness for Browser — control any website via MCP protocol",
    packages=find_namespace_packages(include=["mcp_anything.*"]),
    python_requires=">=3.10",
    install_requires=["fastmcp>=2.0"],
    extras_require={
        "playwright": ["playwright>=1.40"],
    },
    entry_points={
        "console_scripts": [
            "mcp-anything-browser=mcp_anything.browser.server:mcp.run",
        ],
    },
)
