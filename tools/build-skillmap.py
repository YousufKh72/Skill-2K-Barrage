#!/usr/bin/env python
"""Build skillmap.md from the name/description frontmatter of every SKILL.md under the skills root.

Usage: python -I build-skillmap.py [--root LIB]. Default root is the folder above the script's folder.
"""
import argparse
import os
import hashlib
import re
import sys
import tempfile
from collections import defaultdict
from datetime import datetime

SCRIPT = os.path.abspath(__file__)
ROOT = os.path.dirname(os.path.dirname(SCRIPT))
OUT = DUPES = None
SKIP_DIRS = {".git", "node_modules", "_conflicts", ".gemini", "test", "tests", "fixtures", "__snapshots__"}
# Translated copies of docs, e.g. docs\ja-JP, docs\zh-CN, docs\pt-BR, docs\ko
LOCALE_DIR = re.compile(r"^[a-z]{2}(-[A-Za-z]{2,4})?$")
MAX_DESC = 220


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        q, v = v[0], v[1:-1]
        if q == '"':
            v = re.sub(r"\\(.)", lambda m: {"n": " ", "t": " "}.get(m.group(1), m.group(1)), v)
        else:
            v = v.replace("''", "'")
    return v


def parse_frontmatter(text):
    """Return dict with name/description from YAML frontmatter, parsed by hand."""
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    block = []
    for ln in lines[1:]:
        if ln.strip() in ("---", "..."):
            break
        block.append(ln)
    result = {}
    i = 0
    while i < len(block):
        m = re.match(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$", block[i])
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).rstrip()
        i += 1
        # collect indented / blank continuation lines
        cont = []
        while i < len(block) and (block[i].strip() == "" or block[i][0] in " \t"):
            cont.append(block[i].strip())
            i += 1
        if re.match(r"^[>|][+-]?\d*$", val.strip()):
            value = " ".join(c for c in cont if c)
        else:
            parts = [val] + [c for c in cont if c]
            value = " ".join(p for p in parts if p)
            if value[:1] in "\"'":
                value = unquote(value)
        result[key] = value
    return result


def clean(s):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) > MAX_DESC:
        s = s[: MAX_DESC - 1].rstrip() + "\u2026"
    return s


def section_for(rel_parts):
    top = rel_parts[0]
    if top in ("repos", "video", "plugins") and len(rel_parts) > 2:
        return top + "/" + rel_parts[1]
    if top == "local":
        return "local"
    return top if len(rel_parts) > 1 else "(root)"


def content_key(text):
    norm = "\n".join(ln.rstrip() for ln in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"))
    return hashlib.sha1(norm.encode("utf-8", "replace")).hexdigest()


def write_atomic(dest, text):
    fd, tmp = tempfile.mkstemp(prefix=".skillmap-", suffix=".tmp", dir=ROOT)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.replace(tmp, dest)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def main():
    global ROOT, OUT, DUPES
    ap = argparse.ArgumentParser(description="Build skillmap.md for a skill library.")
    ap.add_argument("--root", default=ROOT, help="library folder (default: parent of this script's folder)")
    ROOT = os.path.abspath(ap.parse_args().root)
    OUT = os.path.join(ROOT, "skillmap.md")
    DUPES = os.path.join(ROOT, "skillmap-dupes.md")
    rebuild = 'python -I "%s" --root "%s"' % (SCRIPT, ROOT)
    entries = []
    problems = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        in_docs = os.path.basename(dirpath).lower() == "docs"
        siblings = set(dirnames)

        def is_translation(d):
            # docs\ja-JP style, or a locale folder (ja, zh, vi) that mirrors its parent's folders
            if not LOCALE_DIR.match(d):
                return False
            if in_docs:
                return True
            try:
                kids = {k for k in os.listdir(os.path.join(dirpath, d)) if os.path.isdir(os.path.join(dirpath, d, k))}
            except OSError:
                return False
            return len(kids & siblings) >= 2

        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not is_translation(d)]
        if "SKILL.md" not in filenames:
            continue
        path = os.path.join(dirpath, "SKILL.md")
        rel_parts = os.path.relpath(path, ROOT).split(os.sep)
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
            fm = parse_frontmatter(text)
        except OSError as e:
            problems.append(f"{path}: {e}")
            continue
        name = clean(fm.get("name", "")) or os.path.basename(dirpath)
        desc = clean(fm.get("description", ""))
        win = path
        entries.append((name, desc, win, section_for(rel_parts), rel_parts, content_key(text)))

    # identical content: keep one copy (prefer local/plugins, then fewest path parts, then lowest path)
    groups = defaultdict(list)
    for e in entries:
        groups[e[5]].append(e)
    sections = defaultdict(list)
    by_name = defaultdict(list)
    hidden = []  # (kept path, [hidden paths])
    for g in groups.values():
        g.sort(key=lambda e: (0 if e[4][0] in ("local", "plugins") else 1, len(e[4]), e[2].lower()))
        keep = g[0]
        sections[keep[3]].append((keep[0], keep[1], keep[2]))
        by_name[keep[0]].append((keep[2], keep[3]))
        if len(g) > 1:
            hidden.append((keep[2], [e[2] for e in g[1:]]))
    total = sum(len(v) for v in sections.values())
    nhidden = sum(len(h) for _, h in hidden)
    dups = {n: p for n, p in by_name.items() if len(p) > 1}
    names = sorted(sections)

    out = []
    out.append("# Skill map")
    out.append("")
    out.append("Generated by build-skillmap.py; do not edit. Rebuild: " + rebuild)
    out.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    out.append(f"Total skills: {total}")
    out.append("Identical copies are hidden; see skillmap-dupes.md.")
    out.append("")
    out.append("Read skillmap-notes.md for tiers and warnings.")
    out.append("")
    out.append("## Contents")
    out.append("")
    out.append("| Section | Skills |")
    out.append("|---|---|")
    for s in names:
        out.append(f"| {s} | {len(sections[s])} |")
    out.append("")
    for s in names:
        out.append(f"## {s}")
        out.append("")
        for name, desc, win in sorted(sections[s], key=lambda e: (e[0].lower(), e[2].lower())):
            out.append(f"- **{name}**: {desc} `{win}`")
        out.append("")
    out.append("## Duplicate names")
    out.append("")
    if dups:
        for n in sorted(dups, key=str.lower):
            out.append(f"- name `{n}`:")
            for p, sec in sorted(dups[n], key=lambda x: x[0].lower()):
                out.append(f"  - `{p}` ({sec})")
    else:
        out.append("None.")
    out.append("")

    write_atomic(OUT, "\n".join(out))

    dl = ["# Hidden identical skill copies", "",
          "Generated by build-skillmap.py; do not edit. Rebuild: " + rebuild,
          f"Hidden copies: {nhidden} in {len(hidden)} groups", ""]
    for keep, hs in sorted(hidden, key=lambda x: x[0].lower()):
        dl.append(f"- kept `{keep}`")
        for h in sorted(hs, key=str.lower):
            dl.append(f"  - hidden `{h}`")
    dl.append("")
    write_atomic(DUPES, "\n".join(dl))
    for p in problems:
        print("warning:", p, file=sys.stderr)
    print(f"skills {total} (hidden identical copies {nhidden}), sections {len(sections)}, same name different content {len(dups)}")


if __name__ == "__main__":
    main()
