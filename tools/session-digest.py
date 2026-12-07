#!/usr/bin/env python
"""SessionStart hook: print the Tier 1 digest (tier1-rules.md) that sits next to this script.

If the digest is missing, print one line telling the agent to read the Tier 1 SKILL.md
files listed in its rules file. Never fails: always exits 0.
"""
import os
import sys

FALLBACK = ("Skill kit digest not found (tier1-rules.md). Read the four Tier 1 SKILL.md "
            "files listed in your rules file before the first reply.")


def main():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tier1-rules.md")
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        text = ""
    out = text.strip("\n") + "\n" if text.strip() else FALLBACK + "\n"
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.stdout.write(out)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
