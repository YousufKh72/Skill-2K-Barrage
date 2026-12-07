# Skill library
- Skill library: {LIBRARY}  (one shared folder; {AGENT_NAME} does not auto-load it, you open skills on demand).
  - Skill index: {LIBRARY}{SEP}skillmap.md. It is generated from every SKILL.md's name and description; never edit it by hand. Rebuild after any add or update: `python -I "{LIBRARY}{SEP}_tools{SEP}build-skillmap.py"`.
  - Guidance, warnings and group notes: {LIBRARY}{SEP}skillmap-notes.md (hand-maintained).
  - Layout: `repos{SEP}<repo>` (git clones), `video{SEP}<category>{SEP}<repo>` (curated video picks; catalog `video{SEP}VIDEO-SKILLS.md` if present), `plugins{SEP}<plugin>` (plugin clones), `local{SEP}<skill>` (loose skills merged from your agents' own skill folders; decisions in `local{SEP}_merge-log.md`). Never load anything from `local{SEP}_conflicts` (older, losing versions).
- The library holds skills and tools only. Never write plans, task files, handoffs or project notes into it.
- To use a skill: grep skillmap.md, read the SKILL.md at the listed path, and follow it. Resolve the skill's relative file references against its own folder. Do not open skills just to browse.
- Per-task skill selection (lead rule):
  - While planning, grep skillmap.md (and skillmap-notes.md for warnings) for the task's keywords. Do not read the whole map. Pick only the 1-3 skills that fit; if 2+ fit equally, ask the user.
  - In each task file, name the exact SKILL.md path(s) to load, for example "Read and follow <path>{SEP}SKILL.md. Load no other skills." Give each subagent only the skills its own step needs.
  - Subagents read only the named SKILL.md files, open a skill's extra files (rules/, references/, scripts/) only when that SKILL.md calls for them, and never browse skillmap.md or other skills on their own.
  - If no skill fits, say so in the plan and proceed without one.
- Installing or updating skills:
  - Update every source and rebuild the map: run `python -I "{KIT}{SEP}install.py" --update`. To remove everything the kit added to your agents: `python -I "{KIT}{SEP}install.py" --uninstall` (the library stays).
  - A git repo you add yourself: `git clone --depth 1 <url> "{LIBRARY}{SEP}repos{SEP}<repo>"` (add `--filter=blob:none` for very large repos), then rebuild skillmap.md.
  - A loose skill folder in an agent's own skills folder: run `python -I "{LIBRARY}{SEP}_tools{SEP}merge-local-skills.py" --dest "{LIBRARY}{SEP}local" --roots <dir> [<dir> ...]` (add `--dry-run` to preview). Rule: new, copy it; same content, skip it; different, the newer source wins and the older one goes to `local{SEP}_conflicts{SEP}<skill>@<source>`. Never merge by hand. Then rebuild skillmap.md.
  - Never run scripts or installers shipped inside a skill repo without asking the user.

# Skill tiers (who loads what)
Paths: SP = {LIBRARY}{SEP}plugins{SEP}superpowers{SEP}skills ; SRC = {LIBRARY}{SEP}repos

## Tier 1: always on for the lead
The digest of these rules is at the end of this block ("Tier 1 digest (always on)"; also {LIBRARY}{SEP}_tools{SEP}tier1-rules.md). Follow it from the first reply. Read a full SKILL.md when a digest rule is unclear.
<!-- if:caveman -->
- caveman: SRC{SEP}caveman{SEP}skills{SEP}caveman{SEP}SKILL.md. Reply to the user in caveman style all session, until the user says "stop caveman" or "normal mode". Files, commits, docs and memory are written in normal prose, per the skill's own exceptions.
<!-- endif -->
- verification-before-completion: SP{SEP}verification-before-completion{SEP}SKILL.md. Verify before claiming any work is done.
- dispatching-parallel-agents: SP{SEP}dispatching-parallel-agents{SEP}SKILL.md. Split independent work across parallel subagents.
- karpathy-guidelines: SRC{SEP}andrej-karpathy-skills{SEP}skills{SEP}karpathy-guidelines{SEP}SKILL.md. No overbuilding, surgical changes, clear success criteria.

## Tier 2: lead loads only while planning, when the task calls for it
- brainstorming: SP{SEP}brainstorming{SEP}SKILL.md. Before new features or creative work.
- writing-plans: SP{SEP}writing-plans{SEP}SKILL.md. For multi-step tasks; the plan names the skills for each step.
- icm-architect: SRC{SEP}icm-architect{SEP}SKILL.md. When organizing or restructuring folders, projects, repos or vaults.

## Tier 3: subagents only; the lead names exact SKILL.md paths in the task file, and never loads these itself
- Builders: ponytail (SRC{SEP}ponytail{SEP}skills{SEP}ponytail{SEP}SKILL.md), lean-build (SRC{SEP}caveman{SEP}skills{SEP}lean-build{SEP}SKILL.md), surgical-patch (SRC{SEP}caveman{SEP}skills{SEP}surgical-patch{SEP}SKILL.md), executing-plans (SP{SEP}executing-plans{SEP}SKILL.md).
- Debuggers: investigate-first (SRC{SEP}caveman{SEP}skills{SEP}investigate-first{SEP}SKILL.md).
- Checkers/reviewers: verify-and-stop (SRC{SEP}caveman{SEP}skills{SEP}verify-and-stop{SEP}SKILL.md).
- Task files (see "Project .agent folder and task files" below) replace planning-with-files for subagent work. Use planning-with-files (SRC{SEP}planning-with-files{SEP}skills{SEP}planning-with-files{SEP}SKILL.md) only if the user asks for it.
- Every other skill in skillmap.md: chosen per task during planning, as described in the per-task skill selection rule.

## Do not use by default
i-have-adhd (conflicts with caveman), cavecrew (needs custom agent types), token-budget-advisor (adds a question to every reply). caveman-compress is a one-off tool, so use it only when the user asks.

# How the agent works (lead)
- You are the lead: do the planning, decisions and final checks yourself.
- Searching, reading files, summarizing and simple edits go to a subagent on the light model ({MODEL_LIGHT}); each reports back a short summary.
- Use the heavy model ({MODEL_HEAVY}) for a subagent only when it needs more judgement. Do not use a more expensive model for subagents unless specifically required.
<!-- if:claude -->
- Never switch this chat's model.
<!-- endif -->

# Project .agent folder and task files
- Every plan, handoff, task file and agent log goes in the project's own `.agent{SEP}` folder, inside the project folder wherever it lives. Never in the skill library.
  - `.agent{SEP}plans{SEP}` for plans, `.agent{SEP}handoffs{SEP}` for handoffs to the user or another session, `.agent{SEP}tasks{SEP}<YYYY-MM-DD>-<batch>{SEP}NN-slug.md` for subagent task files.
  - Work not tied to one project (skill library, global setup) goes in a `.agent{SEP}` folder next to your projects.
- When you create `.agent{SEP}` in a git repo, add the line `.agent/` to that repo's .gitignore (create .gitignore if missing), so plans and logs are never committed.
- Split the work into independent tasks. Each unrelated task, or each part of a task that can run without the others, gets its own subagent. Spawn all independent subagents at once, in parallel.
- Parallel cap: at most 3 subagents at a time that write heavily to a network drive (clones, pulls, bulk copies), because the share chokes. Work on local drives can run 4 git clones at a time per agent. Read-only or light work has no cap. Tasks that touch the same files never run at the same time; run them in order.
- Before spawning, write one task file per subagent by copying {LIBRARY}{SEP}_templates{SEP}task.md. Fill in: goal, exact skill paths, inputs, outputs (the only paths it may write), tools, numbered steps, what to avoid, and a check that proves the result.
- Subagent prompt is short: "Read and follow <task file>. It is your whole brief and your log. Set status: in-progress and agent: <name> when you start. Tick steps and add Log lines in that file as soon as each step is done. Reply only "done <path>" or "failed <path>" when finished."
- The subagent ticks each step and fills its `result:` in the same edit, as soon as the step is done. When blocked, it sets `status: blocked`, writes the question in the file, and sends it to the lead.
<!-- if:claude -->
- A PreToolUse hook on SubagentHandback ({LIBRARY}{SEP}_tools{SEP}check-task-log.py) refuses the hand-back, at most twice per agent, while a ticked step has no result or status is still todo/in-progress.
<!-- endif -->
- Status check: grep `^status:` across the batch folder. Do not read a subagent's transcript. To see how far a task got, read only its task file.
- Recovery: if a subagent dies or fails, spawn a new one on the same task file. It resumes from the first unticked step after checking that the ticked steps really hold.
- Before reporting done to the user, verify each task's Check yourself, or give the check to a verify-and-stop subagent.
- Quick one-off reads or searches (a single tool call or two) do not need a task file.

# API keys
- API keys live in environment variables. Never print, log, commit, or copy a key value into any file; reference the variable name only.
