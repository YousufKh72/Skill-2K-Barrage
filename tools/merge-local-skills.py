#!/usr/bin/env python
"""Merge loose skills from agent skills folders into one library folder (LIB/local).

Run with: python -I merge-local-skills.py --dest LIB/local --roots DIR [DIR ...] [--dry-run] [--init]

Decisions use source content hashes and source timestamps recorded in
_sources.json, never the modification time of the library copy.
Skill folders that are links or junctions, or whose real path is inside the
library (the folder above --dest), are skipped.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sys


def is_link(p):
    if os.path.islink(p):
        return True
    j = getattr(os.path, "isjunction", None)
    return bool(j and j(p))


def inside(path, base):
    """True when the real path of `path` is `base` or below it."""
    try:
        rp = os.path.normcase(os.path.realpath(path))
        rb = os.path.normcase(os.path.realpath(base))
        return os.path.commonpath([rp, rb]) == rb
    except ValueError:
        return False


def tag_of(root):
    """Short label for a skills root: ~/.claude/skills -> claude, ~/.gemini/config/skills -> gemini_config."""
    parts = [x for x in root.replace("\\", "/").rstrip("/").split("/") if x][:-1]
    keep = parts[-1:]
    if len(parts) > 1 and not parts[-1].startswith(".") and parts[-2].startswith("."):
        keep = parts[-2:]
    return "_".join(x.lstrip(".") for x in keep) or "root"


def scan(path):
    """Return (content md5, newest file mtime) for a folder; skips .git."""
    files = []
    for d, dirs, fs in os.walk(path):
        dirs[:] = [x for x in dirs if x != ".git"]
        for f in fs:
            full = os.path.join(d, f)
            files.append((os.path.relpath(full, path).replace("\\", "/"), full))
    files.sort()
    h = hashlib.md5()
    newest = 0.0
    for rel, full in files:
        h.update(rel.encode("utf-8") + b"\0")
        with open(full, "rb") as fh:
            h.update(fh.read())
        newest = max(newest, os.stat(full).st_mtime)
    return h.hexdigest(), newest


def fm_name(folder):
    try:
        with open(os.path.join(folder, "SKILL.md"), encoding="utf-8", errors="replace") as f:
            head = f.read(4096)
    except OSError:
        return None
    m = re.match(r"\s*---\r?\n(.*?)\r?\n---", head, re.S)
    if not m:
        return None
    n = re.search(r"^name:\s*(.+?)\s*$", m.group(1), re.M)
    return n.group(1).strip("\"'") if n else None


def list_sources(roots, lib):
    """Yield (name, path, tag) for each real skill folder; links counted separately."""
    out, links = [], []
    for root in roots:
        tag = tag_of(root)
        try:
            names = sorted(os.listdir(root))
        except OSError:
            continue
        for n in names:
            p = root.rstrip("/") + "/" + n
            if not os.path.isdir(p) or n.startswith("."):
                continue
            skill = p + "/SKILL.md"
            if not os.path.isfile(skill):
                continue
            if is_link(p) or is_link(skill) or inside(p, lib):
                links.append((n, p, tag))
                continue
            out.append((n, p, tag))
    return out, links


def copy(src, dst):
    shutil.copytree(src, dst, symlinks=True, ignore=shutil.ignore_patterns(".git"))


def free(path, hashval):
    if not os.path.exists(path):
        return path
    return path + "-" + hashval[:6]


def conflict_has(dest, name, hashval):
    cdir = os.path.join(dest, "_conflicts")
    if not os.path.isdir(cdir):
        return False
    for d in os.listdir(cdir):
        if d.startswith(name + "@") and os.path.isdir(os.path.join(cdir, d)):
            if scan(os.path.join(cdir, d))[0] == hashval:
                return True
    return False


def merge(sources, dest, state, dry):
    rows, tot = [], dict(new=0, same=0, updated=0, kept=0, clash=0)
    cache = {}

    def sc(p):
        if p not in cache:
            cache[p] = scan(p)
        return cache[p]

    for name, S, tag in sources:
        D = os.path.join(dest, name)
        sh, sm = sc(S)
        rec = state.get(name)
        if not os.path.isdir(D):
            if not dry:
                copy(S, D)
                state[name] = dict(source=S, tag=tag, hash=sh, mtime=sm)
            rows.append((name, "new", tag, ""))
            tot["new"] += 1
            if dry:
                state[name] = dict(source=S, tag=tag, hash=sh, mtime=sm)  # keeps later sources consistent
            continue
        sn, dn = fm_name(S), fm_name(D)
        if sn and dn and sn != dn:
            alt = os.path.join(dest, name + "@" + tag)
            key = name + "@" + tag
            if os.path.isdir(alt) and scan(alt)[0] == sh:
                tot["same"] += 1
                continue
            alt = free(alt, sh)
            if not dry:
                copy(S, alt)
                state[os.path.basename(alt)] = dict(source=S, tag=tag, hash=sh, mtime=sm)
            rows.append((name, "name-clash", tag, "frontmatter '%s' vs '%s' -> %s" % (sn, dn, os.path.basename(alt))))
            tot["clash"] += 1
            continue
        if rec and sh == rec["hash"]:
            tot["same"] += 1
            continue
        if sc(D)[0] == sh:
            if not rec:
                state[name] = dict(source=S, tag=tag, hash=sh, mtime=sm)
            tot["same"] += 1
            continue
        old_m = rec["mtime"] if rec else sc(D)[1]  # no record: fall back to local content mtime
        if sm > old_m:
            old_tag = rec["tag"] if rec else "unknown"
            cdir = os.path.join(dest, "_conflicts")
            target = free(os.path.join(cdir, name + "@" + old_tag), sc(D)[0])
            note = "old copy -> _conflicts/%s; mtime %d > %d" % (os.path.basename(target), sm, old_m)
            if not dry:
                os.makedirs(cdir, exist_ok=True)
                shutil.move(D, target)
                copy(S, D)
                cache.pop(D, None)
            state[name] = dict(source=S, tag=tag, hash=sh, mtime=sm)
            rows.append((name, "updated", tag, note))
            tot["updated"] += 1
        else:
            if conflict_has(dest, name, sh):
                tot["same"] += 1
                continue
            cdir = os.path.join(dest, "_conflicts")
            target = free(os.path.join(cdir, name + "@" + tag), sh)
            if not dry:
                os.makedirs(cdir, exist_ok=True)
                copy(S, target)
            rows.append((name, "kept", rec["tag"] if rec else "local",
                         "%s copied to _conflicts; mtime %d vs %d" % (tag, sm, old_m)))
            tot["kept"] += 1
    return rows, tot


def init_state(sources, dest, log_path):  # sources include linked ones (read only)
    """Build state for current local skills by hash-matching sources."""
    by_name = {}
    for n, p, t in sources:
        by_name.setdefault(n, []).append((p, t))
    logged = {}
    if os.path.isfile(log_path):
        with open(log_path, encoding="utf-8") as f:
            for line in f:
                c = [x.strip() for x in line.strip().strip("|").split("|")]
                if len(c) >= 3 and c[1] in ("new", "updated"):
                    logged[c[0]] = c[2]
    state, rows, matched = {}, [], 0
    for name in sorted(os.listdir(dest)):
        D = os.path.join(dest, name)
        if name.startswith("_") or not os.path.isfile(os.path.join(D, "SKILL.md")):
            continue
        dh = scan(D)[0]
        cands = by_name.get(name.split("@")[0], [])
        hit = None
        for p, t in cands:
            h, m = scan(p)
            if h == dh:
                hit = (p, t, h, m)
                break
        if hit:
            state[name] = dict(source=hit[0], tag=hit[1], hash=hit[2], mtime=hit[3])
            matched += 1
            continue
        want = logged.get(name)
        pick = next(((p, t) for p, t in cands if t == want), cands[0] if cands else None)
        if pick:
            h, m = scan(pick[0])
            state[name] = dict(source=pick[0], tag=pick[1], hash=h, mtime=m)
            rows.append((name, "init-unmatched", pick[1], "local hash differs from source; recorded source hash"))
        else:
            rows.append((name, "init-unmatched", "-", "no source found; not recorded"))
    return state, rows, matched


def append_log(log_path, title, rows, totals):
    new = not os.path.isfile(log_path)
    with open(log_path, "a", encoding="utf-8") as f:
        if new:
            f.write("# Merge log\n")
        f.write("\n## %s %s\n\n| skill | action | winning source | note |\n|---|---|---|---|\n"
                % (datetime.date.today().isoformat(), title))
        for r in rows:
            f.write("| %s | %s | %s | %s |\n" % r)
        f.write("\n%s\n" % totals)


def main():
    ap = argparse.ArgumentParser(description="Merge loose skills into a library's local folder.")
    ap.add_argument("--dest", required=True, help="LIB/local")
    ap.add_argument("--roots", nargs="+", required=True, help="agent skills folders to merge from")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--init", action="store_true", help="build state by hash-matching existing local skills")
    a = ap.parse_args()

    dest = os.path.abspath(a.dest).replace("\\", "/")
    lib = os.path.dirname(dest)
    state_path = os.path.join(dest, "_sources.json")
    log_path = os.path.join(dest, "_merge-log.md")

    roots = []
    for r in a.roots:
        r = os.path.abspath(r).replace("\\", "/")
        if not os.path.isdir(r):
            print("note: skipping missing root %s" % r)
        elif inside(r, lib):
            print("note: skipping root inside the library %s" % r)
        else:
            roots.append(r)
    sources, links = list_sources(roots, lib)
    if not a.dry_run:
        os.makedirs(dest, exist_ok=True)

    if a.init:
        state, rows, matched = init_state(sources + links, dest, log_path) if os.path.isdir(dest) else ({}, [], 0)
        line = "init: matched %d / init-unmatched %d" % (matched, len(rows))
        for r in rows:
            print("init-unmatched:", r[0], r[2], r[3])
        if not a.dry_run:
            with open(state_path, "w", encoding="utf-8", newline="\n") as f:
                json.dump(state, f, indent=1, sort_keys=True)
            append_log(log_path, "merge-local-skills.py --init", rows, line)
        print(line)
        return 0

    state = {}
    if os.path.isfile(state_path):
        with open(state_path, encoding="utf-8") as f:
            state = json.load(f)
    rows, t = merge(sources, dest, state, a.dry_run)
    for r in rows:
        print("%s: %s [%s] %s" % (r[1], r[0], r[2], r[3]))
    summary = "new %d, same %d, updated %d, kept %d, skipped-links %d" % (
        t["new"], t["same"], t["updated"], t["kept"], len(links))
    if not a.dry_run:
        with open(state_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(state, f, indent=1, sort_keys=True)
        append_log(log_path, "merge-local-skills.py",
                   rows, summary + (", name-clash %d" % t["clash"] if t["clash"] else ""))
    print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
