"""Task-log hook: stop a subagent from handing back with an unlogged task file.

Wired as PreToolUse (matcher SubagentHandback): denies the hand-back until the task file is fixed.
Also works as a SubagentStop hook, but there the app's own hand-back ends the agent first.

Reads the hook JSON on stdin. Prints a block decision on failure, nothing otherwise.
Never raises: any problem means exit 0 with no output.
"""
import json
import os
import re
import sys
import tempfile

MAX_BYTES = 300 * 1024
DONE = {"done", "failed", "blocked"}
# absolute .md path in a folder `tasks` inside a folder `.agent`; separators may be \, /, or \\ (JSON-escaped)
SEP = r"(?:\\\\|\\|/)"
PATH_RE = re.compile(
    r"(?:[A-Za-z]:" + SEP + r"|/)(?:[^\"'<>|*?\r\n]*?" + SEP + r")?\.agent" + SEP + r"tasks" + SEP
    + r"[^\"'<>|*?\r\n]*?\.md",
    re.IGNORECASE,
)
PLACEHOLDERS = (
    "add one line per finished step",
    "step results go on the step lines",
    "time | event",
    "at the end write a summary",
)


def find_task_path(transcript):
    with open(transcript, "rb") as f:
        text = f.read(MAX_BYTES).decode("utf-8", "replace")
    m = PATH_RE.search(text)
    if not m:
        return None
    return re.sub(r"\\\\", r"\\", m.group(0))


def check(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    problems = []

    status = None
    if lines and lines[0].strip() == "---":
        for ln in lines[1:]:
            if ln.strip() == "---":
                break
            m = re.match(r"\s*status\s*:\s*(.*)$", ln)
            if m:
                status = re.sub(r"\s+#.*$", "", m.group(1)).strip().strip("\"'").lower()
                break
    if status not in DONE:
        problems.append(
            "frontmatter status is '%s'; set it to done, failed or blocked" % (status or "missing")
        )

    any_result = False
    bad_steps = []
    for ln in lines:
        m = re.match(r"\s*-\s*\[[xX]\]\s*(\d+)?[.)]?\s*(.*)$", ln)
        if not m or "result:" not in ln:
            continue
        any_result = True
        after = ln.split("result:", 1)[1].strip()
        if after in ("", "-"):
            bad_steps.append(m.group(1) or "?")
    if bad_steps:
        problems.append(
            "ticked step(s) %s have no result; replace 'result: -' with 'result: <HH:MM> <what happened>'"
            % ", ".join(bad_steps)
        )

    if not any_result:
        in_log = False
        filled = False
        for ln in lines:
            if re.match(r"##\s+Log\b", ln):
                in_log = True
                continue
            if in_log and re.match(r"##\s", ln):
                break
            if in_log:
                s = ln.strip()
                if not s or s.startswith("<!--"):
                    continue
                low = s.lower()
                if any(p in low for p in PLACEHOLDERS):
                    continue
                filled = True
                break
        if not filled:
            problems.append("the '## Log' section has no entries; add one line per finished step")

    return problems


MAX_BLOCKS = 2  # per agent; then let it stop, so a confused agent can never loop forever


def block_count(agent_key, bump):
    # stop_hook_active is already true on a subagent's first real stop (the app's own
    # hand-back hook blocks first), so loops are limited with a per-agent counter instead.
    state = os.path.join(tempfile.gettempdir(), "check-task-log-blocks.json")
    try:
        with open(state, encoding="utf-8") as f:
            counts = json.load(f)
    except Exception:
        counts = {}
    n = counts.get(agent_key, 0)
    if bump:
        counts[agent_key] = n + 1
        with open(state, "w", encoding="utf-8") as f:
            json.dump(counts, f)
    return n


def main():
    data = json.loads(sys.stdin.read() or "{}")
    if not isinstance(data, dict):
        return
    pretool = data.get("hook_event_name") == "PreToolUse"
    if pretool:
        # PreToolUse on SubagentHandback: the agent's message is "done <task file>".
        agent_key = data.get("agent_id")
        if not agent_key:
            return  # not a subagent
        message = str((data.get("tool_input") or {}).get("message", ""))
        m = PATH_RE.search(message)
        path = re.sub(r"\\\\", r"\\", m.group(0)) if m else None
        if not path and data.get("transcript_path"):
            # Fallback: <parent transcript without .jsonl>\subagents\agent-<id>.jsonl
            base = os.path.splitext(data["transcript_path"])[0]
            transcript = os.path.join(base, "subagents", "agent-%s.jsonl" % agent_key)
            if os.path.exists(transcript):
                path = find_task_path(transcript)
    else:
        transcript = data.get("agent_transcript_path")
        if not transcript:
            return
        agent_key = data.get("agent_id") or transcript
        path = find_task_path(transcript)
    if not path or block_count(agent_key, bump=False) >= MAX_BLOCKS:
        return
    problems = check(path)
    if problems:
        block_count(agent_key, bump=True)
        reason = "Task file %s is not properly logged: %s. Fix the file, then hand back again." % (
            path,
            "; ".join(problems),
        )
        if pretool:
            print(json.dumps({"hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny",
                "permissionDecisionReason": reason,
            }}))
        else:
            print(json.dumps({"decision": "block", "reason": reason}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
