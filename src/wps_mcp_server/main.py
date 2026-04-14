"""
WPS MCP Server main entry point.

Provides CLI interface and starts the MCP server.
"""

import asyncio
import sys
from .config import parse_args
from .server import WpsMcpServer


def main(args: list = None) -> None:
    """Main entry point for WPS MCP Server."""
    if args is None:
        args = sys.argv[1:]

    config = parse_args(args)

    server = WpsMcpServer(config)

    try:
        asyncio.run(server.run())
    except KeyboardInterrupt:
        server.shutdown()
        sys.exit(0)


if __name__ == "__main__":
    main()