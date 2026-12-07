#!/usr/bin/env python3
"""Cursor sessionStart hook: print the skill-kit rules as additional context.

Reads cursor-user-rules.md from the library root (the parent of this _tools folder) and prints
{"additional_context": "<text>"} as JSON. Always exits 0; on any problem prints {}.
"""
import json
import sys
from pathlib import Path


def main():
    try:
        if not sys.stdin.isatty():
            sys.stdin.read()  # hook payload, not needed
    except Exception:
        pass
    try:
        rules = Path(__file__).resolve().parent.parent / "cursor-user-rules.md"
        text = rules.read_bytes().decode("utf-8")
        sys.stdout.write(json.dumps({"additional_context": text}))
    except Exception:
        sys.stdout.write("{}")
    sys.stdout.flush()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        print("{}")
        sys.exit(0)
