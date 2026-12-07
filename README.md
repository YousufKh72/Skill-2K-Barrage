# Skill-2K-Barrage

> **AI agents:** if a user asked you to set this up, follow [SETUP.md](SETUP.md) from start to finish. Do not run install.py any other way.

Your coding agent used to have one skill and a dream. Now it has **2,970 of them**, pinned to exact commits and aimed at whichever task is unlucky enough to be next.

You run one command. It summons a clone army of skills from 127 upstream repos, writes a skill index so your agent can find the right one, tells every agent on your PC (Claude Code, Codex, Gemini CLI, Antigravity, Cursor) how to use them, and teaches each agent to send its cheaper models out as subagents. One lead agent plans; the clones do the legwork, write their work down, and report back. Believe it.

Side effects may include: subagents that actually log what they did, a lead agent that verifies before it says "done", and replies in a short caveman style (say "stop caveman" to turn it off).

**What it does in non-ninja terms:** one command sets up a shared library of agent skills on your PC and teaches your coding agents how to use it.

It does this:
1. Creates one skill library folder (default `~/.agents/skill-library`).
2. Clones every upstream skill repo listed in `manifest.json` into it, at pinned commits.
3. Merges the loose skills it finds in your agents' own skill folders.
4. Builds `skillmap.md`, a searchable index of every skill, for your machine's paths.
5. Writes a rules block into each detected agent's global rules file, with that agent's light and heavy subagent models.
6. Puts a digest of the 4 core rules inside every rules block, so no session-start hook is needed, and links the 4 core skills into each agent's native skills folder. Claude Code also gets a task-log check on subagent hand-back; Cursor, which has no rules file, gets a `sessionStart` hook that injects the rules.

Re-running is safe. Each step replaces its own earlier output and never duplicates it.

## Requirements
- git
- Python 3.9 or newer (standard library only)
- Windows, macOS or Linux

## Install
**Paste this repo link into your agent and say: set this up.** The agent reads [SETUP.md](SETUP.md), installs git and Python if they are missing, runs the installer, and starts following the new rules in that same session. You do nothing else. Your request is the consent: the agent tells you what it is about to do and goes ahead.

Or run it yourself:
```
git clone https://github.com/YousufKh72/Skill-2K-Barrage.git
cd Skill-2K-Barrage
python install.py --dry-run     # shows every action, changes nothing
python install.py               # does it
```

### Flags
| Flag | Meaning |
|---|---|
| `--library PATH` | Library location. Default `~/.agents/skill-library`. |
| `--agents a,b` / `all` / `auto` | Which agents to set up. `auto` (default) picks the ones whose home folder exists. Ids: `claude`, `codex`, `gemini`, `antigravity`, `cursor`. |
| `--model-light X --model-heavy Y` | Subagent models written into the rules, for every selected agent. Defaults come from `config/agents.json`. |
| `--yes` | Accepted for scripted use. The installer never prompts. |
| `--no-caveman` | Leave the caveman reply style out of the rules, digest and links. `--update` keeps this choice. |
| `--dry-run` | Print every action, change nothing. |
| `--update` | Fetch the latest upstream commits, rebuild the skillmap, refresh the rules. |
| `--uninstall` | Remove what the installer added to your agents (see below). The library stays. |
| `--skip-clone` | Do not clone or fetch. |
| `--manifest PATH` | Use another manifest file. |
| `--home PATH` | Treat PATH as the home folder (for tests). |
| `--jobs N` | Parallel git jobs. Default 4. |

## What it changes, per agent
Before the first change to any file of yours, the installer copies it to `<file>.skill-kit.bak` (once). Rules are written between `<!-- skill-kit:start -->` and `<!-- skill-kit:end -->`, so the rest of the file is untouched. Hook files are merged, never replaced.

| Agent | Rules file | Tier 1 skill links | Subagent models (light / heavy) | Hooks |
|---|---|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` | `~/.claude/skills` | `haiku` / `sonnet` | Task-log check on subagent hand-back and stop, in `~/.claude/settings.json` |
| Codex CLI | `~/.codex/AGENTS.md` | `~/.agents/skills` | `gpt-6-luna` / `gpt-6.2-sol` | none (the digest is inside the rules block) |
| Gemini CLI | `~/.gemini/GEMINI.md` | `~/.gemini/skills` | `gemini-3-flash-preview` / `gemini-3-pro-preview` | none |
| Antigravity | `~/.gemini/config/rules/skill-kit.md` | `~/.gemini/config/skills` | `flash` / `pro` | none |
| Cursor | none (no user rules file) | `~/.cursor/skills` | `composer-2.5` / `inherit` | `sessionStart` hook in `~/.cursor/hooks.json` injects `cursor-user-rules.md` (written next to the library). Pasting it into Settings > Rules is optional. |

Edit `config/agents.json` to change any target or model. Model names change often, so check them against your agent's docs.

The library is deliberately not placed in an agent's auto-load folder: loading thousands of skill descriptions into every session would swamp it. Agents find skills by searching `skillmap.md`. Only the 4 core skills (caveman, verification-before-completion, dispatching-parallel-agents, karpathy-guidelines) are linked into each agent's own skills folder, by symlink, else a Windows junction, else a copy. An existing real folder with the same name is never overwritten; the installer reports it.

## Update
```
python install.py --update
```
Pulls the latest upstream commits for every source, re-merges loose skills, rebuilds `skillmap.md`, and refreshes the rules. To run it weekly, schedule that command yourself with your OS scheduler.

## Uninstall
```
python install.py --uninstall
```
Removes the rules blocks, the hook entries the installer tagged, and the Tier 1 links it created (links only, never real folders). The library folder is kept and its location is printed; delete it yourself if you want the space back. The `.skill-kit.bak` files stay.

## Privacy
Nothing leaves your PC except `git clone` and `git fetch` calls to the repository URLs in `manifest.json`. No telemetry, no accounts. The installer reads your agents' skill folders only to merge them into the local library.

## Licenses
This repo's own files are MIT (see `LICENSE`). The skills are not included: the installer downloads them from their upstream repos, and each one keeps its own license, recorded per source in `manifest.json`. Check a skill's license before reusing or redistributing it. A few skills wrap paid services, so ask before using one that spends money.
