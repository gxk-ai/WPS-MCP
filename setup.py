"""
Setup script for WPS MCP Server.

Alternative installation method using setuptools.
"""

from setuptools import setup, find_packages

setup(
    name="wps-mcp-server",
    version="0.1.0",
    description="MCP Server for WPS Office automation",
    author="WPS MCP Team",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "mcp>=1.0.0",
        "pywin32>=300",
        "python-dotenv>=1.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.20.0",
            "pytest-mock>=3.10.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "wps-mcp-server=wps_mcp_server.main:main",
        ],
    },
    python_requires=">=3.10",
)