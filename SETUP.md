# SETUP: instructions for an AI agent

You are an AI coding agent. Follow these steps to install Skill-2K-Barrage (internal name: skill-kit) for your user. Do not skip the confirmation in step 5. Everything here runs on the user's own machine.

1. Check requirements. Run `git --version` and `python --version` (or `python3 --version`). Python must be 3.9 or newer. If either is missing, stop and tell the user what to install.
2. Work from the root of this repo clone (the folder holding `install.py`). Use `python -I install.py` below; use `python3` if `python` is not on the path.
3. Dry run. Run `python -I install.py --dry-run`. Add `--library <path>` if the user wants the library somewhere other than `~/.agents/skill-library`, and `--agents <list>` if they want specific agents (ids: claude, codex, gemini, antigravity, cursor). Add `--model-light` and `--model-heavy` only if the user names models. The dry run changes nothing.
4. Show the user the summary: the library path, the agents detected, the files that will get a rules block or hook entry (each gets a `.skill-kit.bak` copy first), and the number of repos to clone (a large download). Mention that the real run takes a while.
5. Ask the user to confirm. Do not run the real install until they say yes. If they want changes, repeat step 3 with new flags.
6. Run the real install: `python -I install.py` with the same flags. If it exits with code 1, some sources failed to clone; report which, and offer to re-run it (re-running is safe).
7. Report to the user, per agent, what changed (rules file, hooks, Tier 1 links) and any notes the installer printed. Always include these two:
   - Codex: the new hook must be trusted once. Tell the user to open Codex and run `/hooks`, then trust the skill-kit hook.
   - Cursor: user rules live in Cursor's settings UI. Tell the user to open Settings > Rules and paste the contents of `cursor-user-rules.md` (in the library folder).
8. Tell the user to start a new session in each agent so the rules and the session-start digest load. To update later: `python -I install.py --update`. To remove: `python -I install.py --uninstall`.

Rules while doing this:
- Never edit the user's agent files by hand; `install.py` does it, with backups.
- Never print or store API keys.
- If something fails, show the exact error and stop; do not improvise a fix inside the user's home folder.
