#!/usr/bin/env python3
"""skill-kit installer: one shared skill library, rules and hooks for your coding agents.

Standard library only, Python 3.9+. Run with: python -I install.py [options]
"""
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT_VERSION = "0.1.0"
REPO = Path(__file__).resolve().parent
START = "<!-- skill-kit:start -->"
END = "<!-- skill-kit:end -->"
# session-digest.py is no longer wired in; its marker stays so old installs get cleaned.
OURS_MARKERS = ("/_tools/session-digest.py", "/_tools/check-task-log.py", "/_tools/cursor-context.py")
ANTIGRAVITY_KEY = "skill-kit-digest"
TIER1 = [
    ("caveman", "repos/caveman/skills/caveman"),
    ("verification-before-completion", "plugins/superpowers/skills/verification-before-completion"),
    ("dispatching-parallel-agents", "plugins/superpowers/skills/dispatching-parallel-agents"),
    ("karpathy-guidelines", "repos/andrej-karpathy-skills/skills/karpathy-guidelines"),
]


class Ctx:
    def __init__(self, home, lib, dry, caveman=True):
        self.home = home
        self.lib = lib
        self.dry = dry
        self.caveman = caveman
        self.failed = []
        self.unpinned = {}
        self.baked = set()

    def say(self, msg):
        print(msg, flush=True)

    def act(self, msg):
        """Announce an action. Returns True when it should really run."""
        if self.dry:
            print("[dry-run] would " + msg, flush=True)
            return False
        return True


# ---------------------------------------------------------------- helpers

def expand(p, home):
    if p is None:
        return None
    if p == "~":
        return Path(home)
    if p.startswith("~/") or p.startswith("~\\"):
        return Path(home) / p[2:]
    return Path(p)


def is_link(p):
    p = Path(p)
    if p.is_symlink():
        return True
    if os.name == "nt":
        try:
            return bool(os.lstat(p).st_file_attributes & 0x400)
        except (OSError, AttributeError):
            return False
    return False


def remove_link(p):
    try:
        os.unlink(p)
    except OSError:
        os.rmdir(p)


def read_text(p):
    return Path(p).read_bytes().decode("utf-8")


def write_text(ctx, p, text, what="write"):
    p = Path(p)
    if not ctx.act("%s %s" % (what, p)):
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def backup_once(ctx, p):
    p = Path(p)
    bak = p.with_name(p.name + ".skill-kit.bak")
    if p.exists() and not bak.exists() and str(p) not in ctx.baked:
        if ctx.act("back up %s to %s" % (p, bak.name)):
            shutil.copy2(p, bak)
        ctx.baked.add(str(p))


def render(text, agent_id, cfg, ctx, rules_file):
    out = []
    keep = True
    in_block = False
    for line in text.replace("\r\n", "\n").split("\n"):
        m = re.match(r"^\s*<!--\s*if:([A-Za-z0-9_,\- ]+?)\s*-->\s*$", line)
        if m:
            ids = [x.strip() for x in m.group(1).split(",")]
            keep = agent_id in ids or ("caveman" in ids and ctx.caveman)
            in_block = True
            continue
        if re.match(r"^\s*<!--\s*endif\s*-->\s*$", line):
            keep = True
            in_block = False
            continue
        if keep:
            out.append(line)
    body = "\n".join(out)
    repl = {
        "{LIBRARY}": str(ctx.lib),
        "{KIT}": str(REPO),
        "{AGENT}": agent_id,
        "{AGENT_NAME}": cfg.get("name", agent_id),
        "{MODEL_LIGHT}": cfg.get("model_light", ""),
        "{MODEL_HEAVY}": cfg.get("model_heavy", ""),
        "{RULES_FILE}": str(rules_file) if rules_file else "",
        "{SEP}": os.sep,
    }
    for k, v in repl.items():
        body = body.replace(k, v)
    return body


def git(args, cwd=None, check=True):
    cmd = ["git", "-c", "core.longpaths=true", "-c", "advice.detachedHead=false"] + args
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args[:2]), (r.stderr or r.stdout).strip()[-300:]))
    return r


def head_sha(dest):
    if not (Path(dest) / ".git").exists():
        return None
    r = git(["rev-parse", "HEAD"], cwd=str(dest), check=False)
    return r.stdout.strip() if r.returncode == 0 else None


# ---------------------------------------------------------------- clone

def fallback_default_branch(src, dest, ctx, why):
    """Pinned commit is unavailable: use the remote's default branch, mark the source unpinned."""
    r = git(["ls-remote", "--symref", "origin", "HEAD"], cwd=str(dest))
    m = re.search(r"^ref:\s*refs/heads/(\S+)\s+HEAD", r.stdout, re.M)
    if m:
        branch = m.group(1)
        git(["fetch", "--depth", "1", "origin", "refs/heads/" + branch], cwd=str(dest))
    else:
        branch = "HEAD"
        git(["fetch", "--depth", "1", "origin", "HEAD"], cwd=str(dest))
    git(["checkout", "-q", "--detach", "FETCH_HEAD"], cwd=str(dest))
    sha = head_sha(dest) or "?"
    ctx.unpinned[src["id"]] = {"unpinned": True, "reason": why, "branch": branch, "sha": sha}
    return "fallback", "pinned commit unavailable, using %s %s" % (branch, sha[:10])


def sync_source(src, ctx, update):
    sid = src["id"]
    dest = (ctx.lib / src["path"]).resolve()
    lib_real = ctx.lib.resolve()
    if lib_real not in dest.parents:
        return sid, "failed", "path escapes library: %s" % src["path"]
    commit = src.get("commit")
    cur = head_sha(dest)
    try:
        if not update and cur and commit and cur == commit:
            return sid, "ok", "already at %s" % commit[:10]
        if ctx.dry:
            return sid, "dry", "would %s %s" % ("update" if update else "clone", src["url"])
        dest.mkdir(parents=True, exist_ok=True)
        if not (dest / ".git").exists():
            git(["init", "-q"], cwd=str(dest))
        git(["config", "core.longpaths", "true"], cwd=str(dest), check=False)
        r = git(["remote", "get-url", "origin"], cwd=str(dest), check=False)
        if r.returncode != 0:
            git(["remote", "add", "origin", src["url"]], cwd=str(dest))
        elif r.stdout.strip() != src["url"]:
            git(["remote", "set-url", "origin", src["url"]], cwd=str(dest))
        if update or not commit:
            git(["fetch", "--depth", "1", "origin", "HEAD"], cwd=str(dest))
            git(["checkout", "-q", "--detach", "FETCH_HEAD"], cwd=str(dest))
            ctx.unpinned.pop(sid, None)
        else:
            f = git(["fetch", "--depth", "1", "origin", commit], cwd=str(dest), check=False)
            if f.returncode == 0:
                git(["checkout", "-q", "--detach", "FETCH_HEAD"], cwd=str(dest))
                ctx.unpinned.pop(sid, None)
            else:
                why = (f.stderr or f.stdout).strip()[-200:]
                st, msg = fallback_default_branch(src, dest, ctx, why)
                return sid, st, msg
        return sid, "ok", "at %s" % (head_sha(dest) or "?")[:10]
    except Exception as e:  # report and continue
        return sid, "failed", str(e)


def sync_all(sources, ctx, update, jobs):
    results = []
    total = len(sources)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        futs = [ex.submit(sync_source, s, ctx, update) for s in sources]
        for n, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            res = fut.result()
            results.append(res)
            sid, st, msg = res
            tag = "[%d/%d]" % (n, total)
            if st == "failed":
                ctx.failed.append(sid)
                ctx.say("%s FAILED %s: %s" % (tag, sid, msg))
            elif st == "fallback":
                ctx.say("%s fallback %s: %s" % (tag, sid, msg))
            elif st == "ok":
                ctx.say("%s ok %s" % (tag, sid))
            else:
                ctx.say("%s %s %s: %s" % (tag, st, sid, msg))
    return results


# ---------------------------------------------------------------- rules block

def apply_rules_block(ctx, path, body):
    path = Path(path)
    block = "%s\n%s\n%s" % (START, body.strip("\n"), END)
    existing = read_text(path) if path.exists() else None
    eol = "\r\n" if existing and "\r\n" in existing else "\n"
    text = existing.replace("\r\n", "\n") if existing is not None else ""
    pat = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if pat.search(text):
        new = pat.sub(lambda m: block, text, count=1)
    elif text.strip():
        new = text.rstrip("\n") + "\n\n" + block + "\n"
    else:
        new = block + "\n"
    if existing is not None and new == text:
        return "unchanged"
    if existing is not None:
        backup_once(ctx, path)
    write_text(ctx, path, new.replace("\n", eol), "write rules block to")
    return "created" if existing is None else "updated"


def remove_rules_block(ctx, path):
    path = Path(path)
    if not path.exists():
        return "none"
    existing = read_text(path)
    eol = "\r\n" if "\r\n" in existing else "\n"
    text = existing.replace("\r\n", "\n")
    m = re.search(re.escape(START) + r".*?" + re.escape(END), text, re.S)
    if not m:
        return "none"
    before = text[:m.start()].rstrip("\n")
    after = text[m.end():].lstrip("\n")
    if not before and not after.strip():
        if ctx.act("delete now-empty %s" % path):
            path.unlink()
        return "removed (file deleted)"
    new = before + ("\n\n" if before and after else "") + after
    new = new.rstrip("\n") + "\n"
    backup_once(ctx, path)
    write_text(ctx, path, new.replace("\n", eol), "remove rules block from")
    return "removed"


# ---------------------------------------------------------------- hooks

def is_ours(h):
    if not isinstance(h, dict):
        return False
    cmd = str(h.get("command", "")).replace("\\", "/")
    return any(m in cmd for m in OURS_MARKERS)


def strip_group_list(lst):
    """Remove our hook entries from a list of groups. Returns (new_list, changed)."""
    new, changed = [], False
    for g in lst:
        if isinstance(g, dict) and isinstance(g.get("hooks"), list):
            kept = [h for h in g["hooks"] if not is_ours(h)]
            if len(kept) != len(g["hooks"]):
                changed = True
                if not kept:
                    continue
                g = dict(g, hooks=kept)
        elif is_ours(g):
            changed = True
            continue
        new.append(g)
    return new, changed


def mut_group_format(data, cmds, remove):
    """claude, codex, gemini: hooks.<Event> = [ {matcher?, hooks:[...]} ]. Also cleans old session-digest entries."""
    hooks = data.get("hooks")
    if hooks is None:
        if remove or not any(cmds.values()):
            return
        hooks = data["hooks"] = {}
    if not isinstance(hooks, dict):
        return
    stripped = False
    for ev in list(hooks):
        if isinstance(hooks[ev], list):
            new, changed = strip_group_list(hooks[ev])
            if changed:
                stripped = True
                if new:
                    hooks[ev] = new
                else:
                    del hooks[ev]
    if remove:
        if not hooks and "hooks" in data:
            del data["hooks"]
        return

    def entry(cmd, nm=None):
        e = {"type": "command", "command": cmd}
        return dict([("name", nm)] + list(e.items())) if nm else e

    if cmds.get("task_log"):
        hooks.setdefault("PreToolUse", []).append(
            {"matcher": "SubagentHandback", "hooks": [entry(cmds["task_log"])]})
        hooks.setdefault("SubagentStop", []).append({"hooks": [entry(cmds["task_log"])]})
    elif stripped and not hooks:
        del data["hooks"]


def mut_antigravity(data, cmds, remove):
    cur = data.get(ANTIGRAVITY_KEY)
    if remove:
        if isinstance(cur, dict):
            del data[ANTIGRAVITY_KEY]
        return
    # no hook is installed any more; the old session-digest entry above is only removed
    if isinstance(cur, dict):
        del data[ANTIGRAVITY_KEY]


def mut_cursor(data, cmds, remove):
    hooks = data.get("hooks")
    if hooks is None:
        if remove or not cmds.get("context"):
            return
        hooks = data["hooks"] = {}
    if not isinstance(hooks, dict):
        return
    lst = hooks.get("sessionStart")
    if isinstance(lst, list):
        new = [h for h in lst if not is_ours(h)]
        if len(new) != len(lst):
            if new:
                hooks["sessionStart"] = new
            else:
                del hooks["sessionStart"]
    if remove:
        return
    if cmds.get("context"):
        data.setdefault("version", 1)
        hooks.setdefault("sessionStart", []).append({"command": cmds["context"]})


def update_json(ctx, path, mutate, remove):
    path = Path(path)
    if path.exists():
        try:
            raw = read_text(path)
            data = json.loads(raw) if raw.strip() else {}
        except ValueError:
            return "skipped (not valid JSON, left alone)"
        if not isinstance(data, dict):
            return "skipped (not a JSON object, left alone)"
    else:
        if remove:
            return "none"
        data = {}
    existed = path.exists()
    before = json.dumps(data, sort_keys=True)
    mutate(data)
    if json.dumps(data, sort_keys=True) == before and (existed or remove):
        return "unchanged"
    if existed:
        backup_once(ctx, path)
    write_text(ctx, path, json.dumps(data, indent=2, ensure_ascii=False) + "\n", "merge hooks into")
    return "updated" if existed else "created"


def hook_commands(ctx, hooks_cfg):
    """Hook command lines. They use the absolute interpreter running this installer."""
    exe = Path(sys.executable).as_posix() if sys.executable else "python"
    tools = ctx.lib / "_tools"

    def cmd(script, powershell=False):
        c = '"%s" -I "%s"' % (exe, (tools / script).as_posix())
        return "& " + c if powershell else c

    out = {}
    if hooks_cfg.get("task_log"):
        out["task_log"] = cmd("check-task-log.py")
    if hooks_cfg.get("context_hook"):
        # Cursor runs hook commands through PowerShell on Windows
        out["context"] = cmd("cursor-context.py", powershell=(os.name == "nt"))
    return out


def merge_hooks(ctx, cfg, remove=False):
    hc = cfg.get("hooks")
    if not hc:
        return "none"
    cmds = hook_commands(ctx, hc)
    fmt = hc["format"]
    path = expand(hc["file"], ctx.home)
    if not cmds and not path.exists():
        return "none"
    if fmt in ("claude", "codex", "gemini"):
        mut = lambda d: mut_group_format(d, cmds, remove)
    elif fmt == "antigravity":
        mut = lambda d: mut_antigravity(d, cmds, remove)
    elif fmt == "cursor":
        mut = lambda d: mut_cursor(d, cmds, remove)
    else:
        return "skipped (unknown hook format %s)" % fmt
    return update_json(ctx, path, mut, remove)


# ---------------------------------------------------------------- tier 1 links

def make_link(src, dest):
    try:
        os.symlink(str(src), str(dest), target_is_directory=True)
        return "symlink"
    except (OSError, NotImplementedError, AttributeError):
        pass
    if os.name == "nt":
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(dest), str(src)],
                           capture_output=True, text=True)
        if r.returncode == 0 and os.path.lexists(dest):
            return "junction"
    shutil.copytree(str(src), str(dest))
    return "copy"


def link_tier1(ctx, skills_dir):
    res = {"linked": [], "ok": [], "kept": [], "missing": []}
    for name, rel in TIER1:
        if name == "caveman" and not ctx.caveman:
            continue
        src = ctx.lib / rel
        dest = skills_dir / name
        if not (src / "SKILL.md").exists():
            res["missing"].append(name)
            continue
        if os.path.lexists(dest):
            if is_link(dest):
                if os.path.realpath(dest) == os.path.realpath(src):
                    res["ok"].append(name)
                else:
                    res["kept"].append(name + " (link to somewhere else)")
            else:
                res["kept"].append(name + " (real folder exists)")
            continue
        if ctx.act("link %s -> %s" % (dest, src)):
            skills_dir.mkdir(parents=True, exist_ok=True)
            kind = make_link(src, dest)
            res["linked"].append("%s [%s]" % (name, kind))
        else:
            res["linked"].append(name)
    return res


def unlink_tier1(ctx, skills_dir, only=None):
    removed, copies = [], []
    lib_real = os.path.realpath(ctx.lib)
    for name, _rel in TIER1:
        if only and name not in only:
            continue
        dest = skills_dir / name
        if not os.path.lexists(dest):
            continue
        if is_link(dest):
            target = os.path.realpath(dest)
            if target == lib_real or target.startswith(lib_real + os.sep):
                if ctx.act("remove link %s" % dest):
                    remove_link(dest)
                removed.append(name)
        else:
            copies.append(name)
    return removed, copies


# ---------------------------------------------------------------- main steps

def load_json(p):
    return json.loads(read_text(p))


def select_agents(arg, config, home, uninstall):
    all_ids = list(config["agents"])
    if arg == "all":
        return all_ids
    if arg == "auto":
        if uninstall:
            return all_ids
        return [a for a in all_ids
                if any(expand(d, home).exists() for d in config["agents"][a].get("detect", []))]
    ids = [x.strip() for x in arg.split(",") if x.strip()]
    bad = [x for x in ids if x not in config["agents"]]
    if bad:
        raise SystemExit("error: unknown agent(s): %s (known: %s)" % (", ".join(bad), ", ".join(all_ids)))
    return ids


def run_tool(ctx, script, args, label):
    cmd = [sys.executable, "-I", str(ctx.lib / "_tools" / script)] + args
    if not ctx.act("run %s" % label):
        return
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    lines = (r.stdout or "").strip().splitlines()
    ctx.say("  %s: %s" % (label, lines[-1] if lines else "(no output)"))
    if r.returncode != 0:
        ctx.say("  WARNING %s exited %d: %s" % (label, r.returncode, (r.stderr or "").strip()[-300:]))


def install(args, ctx, config, manifest):
    agents = select_agents(args.agents, config, ctx.home, False)
    cfgs = {}
    for a in agents:
        c = dict(config["agents"][a])
        if args.model_light:
            c["model_light"] = args.model_light
        if args.model_heavy:
            c["model_heavy"] = args.model_heavy
        cfgs[a] = c
    ctx.say("Library: %s" % ctx.lib)
    ctx.say("Caveman style: %s" % ("on" if ctx.caveman else "off (--no-caveman)"))
    ctx.say("Agents: %s" % (", ".join(agents) if agents else "(none detected; library only)"))

    # clone / update
    sources = manifest.get("sources", [])
    if args.skip_clone:
        ctx.say("Skipping clone (--skip-clone).")
    else:
        ctx.say("Sources (%d):" % len(sources))
        if ctx.act("create %s" % ctx.lib):
            ctx.lib.mkdir(parents=True, exist_ok=True)
        sync_all(sources, ctx, args.update, args.jobs)

    # tools and templates
    primary = agents[0] if agents else "claude"
    pcfg = cfgs.get(primary) or dict(config["agents"].get(primary, {}))
    tools_src = REPO / "tools"
    if tools_src.is_dir():
        for f in sorted(tools_src.iterdir()):
            if f.is_file():
                if ctx.act("copy %s to %s" % (f.name, ctx.lib / "_tools")):
                    (ctx.lib / "_tools").mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, ctx.lib / "_tools" / f.name)
    else:
        ctx.say("  WARNING: %s missing, no tools copied" % tools_src)
    core = REPO / "core"
    for name, target in (("tier1-rules.md", ctx.lib / "_tools" / "tier1-rules.md"),
                         ("task.md", ctx.lib / "_templates" / "task.md")):
        if (core / name).exists():
            write_text(ctx, target, render(read_text(core / name), primary, pcfg, ctx, None), "render")
        else:
            ctx.say("  WARNING: core/%s missing" % name)
    if (core / "skillmap-notes.md").exists():
        if ctx.act("copy skillmap-notes.md to library"):
            ctx.lib.mkdir(parents=True, exist_ok=True)
            shutil.copy2(core / "skillmap-notes.md", ctx.lib / "skillmap-notes.md")
    else:
        ctx.say("  WARNING: core/skillmap-notes.md missing")

    # merge loose skills
    roots = []
    for d in [cfgs[a]["skills_dir"] for a in agents] + ["~/.agents/skills"]:
        p = expand(d, ctx.home)
        if p.is_dir() and str(p) not in roots:
            roots.append(str(p))
    if ctx.act("create %s" % (ctx.lib / "local")):
        (ctx.lib / "local").mkdir(parents=True, exist_ok=True)
    if roots:
        margs = ["--dest", str(ctx.lib / "local"), "--roots"] + roots
        run_tool(ctx, "merge-local-skills.py", margs, "merge-local-skills")
    else:
        ctx.say("  merge-local-skills: no skill folders found, nothing to merge")
    run_tool(ctx, "build-skillmap.py", ["--root", str(ctx.lib)], "build-skillmap")

    # per agent
    summary = []
    for a in agents:
        c = cfgs[a]
        lines = ["[%s] %s" % (a, c["name"])]
        rules_tpl = core / "rules.md"
        rf = expand(c["rules_file"], ctx.home) if c.get("rules_file") else ctx.lib / "cursor-user-rules.md"
        lines.append("  rules file: %s" % rf)
        if rules_tpl.exists():
            body = render(read_text(rules_tpl), a, c, ctx, rf)
            if (core / "tier1-rules.md").exists():
                digest = render(read_text(core / "tier1-rules.md"), a, c, ctx, rf)
                body = body.rstrip("\n") + "\n\n# Tier 1 digest (always on)\n" + digest.strip("\n") + "\n"
            if c.get("rules_file"):
                lines.append("  rules: %s" % apply_rules_block(ctx, rf, body))
            else:
                write_text(ctx, rf, body.strip("\n") + "\n", "write")
                lines.append("  rules: written; injected into every session by the sessionStart hook "
                             "(pasting the file into Settings > Rules is optional)")
        else:
            lines.append("  rules: SKIPPED, core/rules.md missing")
        if not ctx.caveman:
            unlink_tier1(ctx, expand(c["skills_dir"], ctx.home), only=["caveman"])
        t = link_tier1(ctx, expand(c["skills_dir"], ctx.home))
        lines.append("  tier-1 links: %d linked, %d already ok, %d kept, %d skipped (source missing)"
                     % (len(t["linked"]), len(t["ok"]), len(t["kept"]), len(t["missing"])))
        for k in t["kept"]:
            lines.append("    kept existing: " + k)
        lines.append("  hooks: %s" % merge_hooks(ctx, c))
        if c.get("note"):
            lines.append("  note: " + c["note"])
        summary.append("\n".join(lines))

    # state
    if not ctx.dry:
        state_path = ctx.lib / "_state.json"
        try:
            state = load_json(state_path) if state_path.exists() else {}
        except ValueError:
            state = {}
        commits = dict(state.get("installed_commits", {}))
        for s in sources:
            sha = head_sha(ctx.lib / s["path"])
            if sha:
                commits[s["id"]] = sha
        ids = {x["id"] for x in sources}
        unpinned = {k: v for k, v in state.get("unpinned", {}).items() if k not in ids}
        unpinned.update(ctx.unpinned)
        state.update({"installed_commits": commits, "agents": agents, "kit_version": KIT_VERSION,
                      "caveman": ctx.caveman, "unpinned": unpinned})
        write_text(ctx, state_path, json.dumps(state, indent=2) + "\n", "write")
    ctx.say("")
    ctx.say("Summary")
    for s in summary:
        ctx.say(s)
    if ctx.unpinned:
        ctx.say("")
        ctx.say("Sources using their default branch (pinned commit unavailable): %s" % ", ".join(sorted(ctx.unpinned)))
    if ctx.failed:
        ctx.say("")
        ctx.say("Sources that failed: %s" % ", ".join(ctx.failed))
    return 1 if ctx.failed else 0


def uninstall(args, ctx, config):
    agents = select_agents(args.agents, config, ctx.home, True)
    ctx.say("Uninstall (library kept at %s)" % ctx.lib)
    for a in agents:
        c = config["agents"][a]
        lines = ["[%s]" % a]
        if c.get("rules_file"):
            lines.append("  rules: %s" % remove_rules_block(ctx, expand(c["rules_file"], ctx.home)))
        removed, copies = unlink_tier1(ctx, expand(c["skills_dir"], ctx.home))
        lines.append("  tier-1 links removed: %s" % (", ".join(removed) or "none"))
        if copies:
            lines.append("  left real folders alone: %s" % ", ".join(copies))
        lines.append("  hooks: %s" % merge_hooks(ctx, c, remove=True))
        ctx.say("\n".join(lines))
    ctx.say("Your skill library and its clones were not deleted: %s" % ctx.lib)
    return 0


def git_hint():
    if os.name == "nt":
        return "winget install --id Git.Git -e --silent --accept-source-agreements --accept-package-agreements"
    if sys.platform == "darwin":
        return "xcode-select --install   (or: brew install git)"
    return "sudo apt-get install -y git   (or your distro's package manager)"


def build_parser():
    p = argparse.ArgumentParser(
        prog="install.py",
        description="Set up a shared skill library and wire it into your coding agents.")
    p.add_argument("--library", help="library folder (default ~/.agents/skill-library)")
    p.add_argument("--agents", default="auto",
                   help="comma list of claude,codex,gemini,antigravity,cursor, or 'all', or 'auto' (detect; default)")
    p.add_argument("--model-light", help="light subagent model, applied to every selected agent")
    p.add_argument("--model-heavy", help="heavy subagent model, applied to every selected agent")
    p.add_argument("--yes", action="store_true", help="accepted for scripted use; the installer never prompts")
    p.add_argument("--no-caveman", action="store_true",
                   help="leave the caveman reply style out of rules, digest and links (--update keeps the choice)")
    p.add_argument("--dry-run", action="store_true", help="print every action, change nothing")
    p.add_argument("--update", action="store_true", help="fetch each source's default branch and rebuild")
    p.add_argument("--uninstall", action="store_true",
                   help="remove rules blocks, hooks and Tier 1 links; keep the library")
    p.add_argument("--skip-clone", action="store_true", help="do not clone or fetch sources")
    p.add_argument("--manifest", help="manifest.json to use instead of the one in the repo")
    p.add_argument("--home", help="use this folder instead of your home folder (testing)")
    p.add_argument("--jobs", type=int, default=4, help="parallel clones (default 4)")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if sys.version_info < (3, 9):
        print("error: Python 3.9 or newer is required.", file=sys.stderr)
        return 2
    if not args.skip_clone and not args.uninstall and shutil.which("git") is None:
        print("error: git is required but was not found on PATH. Install it and re-run: %s" % git_hint(),
              file=sys.stderr)
        return 2
    home = Path(args.home).expanduser().resolve() if args.home else Path.home()
    lib = Path(args.library).expanduser() if args.library else home / ".agents" / "skill-library"
    lib = lib.resolve() if lib.is_absolute() else (Path.cwd() / lib).resolve()
    ctx = Ctx(home, lib, args.dry_run, caveman=not args.no_caveman)
    if args.update and not args.no_caveman and (lib / "_state.json").exists():
        try:
            ctx.caveman = bool(load_json(lib / "_state.json").get("caveman", True))
        except ValueError:
            pass
    cfg_path = REPO / "config" / "agents.json"
    if not cfg_path.exists():
        print("error: %s not found" % cfg_path, file=sys.stderr)
        return 2
    config = load_json(cfg_path)
    if args.uninstall:
        return uninstall(args, ctx, config)
    man_path = Path(args.manifest) if args.manifest else REPO / "manifest.json"
    if args.skip_clone and not man_path.exists():
        manifest = {"sources": []}
    elif not man_path.exists():
        print("error: manifest not found: %s" % man_path, file=sys.stderr)
        return 2
    else:
        manifest = load_json(man_path)
    return install(args, ctx, config, manifest)


if __name__ == "__main__":
    sys.exit(main())
