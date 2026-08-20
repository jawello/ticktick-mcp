#!/usr/bin/env python3
"""Entry point for `python server.py`.

The implementation lives in the `ticktick_mcp` package. This file used to be a
second full copy of it, and the copies had already drifted: the package grew
the Focus and Habit tools while this file still served the older set, so which
tools you got depended on which command started the server.
"""

from ticktick_mcp.server import main, mcp

__all__ = ["main", "mcp"]

if __name__ == "__main__":
    main()
