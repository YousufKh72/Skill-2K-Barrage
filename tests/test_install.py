"""Offline tests for install.py. Everything runs inside a temp dir with a fake home."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REAL_REPO = Path(__file__).resolve().parent.parent
START = "<!-- skill-kit:start -->"
END = "<!-- skill-kit:end -->"

STUB_TOOLS = {
    "build-skillmap.py": "import sys\nprint('skills 0 (hidden identical copies 0), sections 0, same name different content 0')\n",
    "merge-local-skills.py": "import sys\nprint('new 0, same 0, updated 0, kept 0, skipped-links 0')\n",
    "check-task-log.py": "import sys\nsys.exit(0)\n",
    "session-digest.py": "print('digest')\n",
}
STUB_CORE = {
    "rules.md": "Rules for {AGENT_NAME} ({AGENT}).\nLibrary: {LIBRARY}\nModels: {MODEL_LIGHT} / {MODEL_HEAVY}\n"
                "File: {RULES_FILE}\nKit: {KIT}{SEP}install.py\n<!-- if:claude -->\nclaude only line\n<!-- endif -->\n"
                "<!-- if:caveman -->\ncaveman rules line\n<!-- endif -->\n",
    "tier1-rules.md": "Tier 1 digest. Library {LIBRARY}{SEP}repos\n<!-- if:caveman -->\ncaveman digest line\n<!-- endif -->\n",
    "task.md": "Task template {LIBRARY}\n",
    "skillmap-notes.md": "notes\n",
}


def git(args, cwd):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.test", "-c", "commit.gpgsign=false"] + args,
        cwd=str(cwd), check=True, capture_output=True, text=True).stdout.strip()


def tree_hash(root):
    h = hashlib.sha256()
    for dp, dn, fn in os.walk(root):
        dn.sort()
        rel = os.path.relpath(dp, root)
        h.update(("D:" + rel + "\n").encode())
        for f in sorted(fn):
            p = os.path.join(dp, f)
            h.update(("F:" + os.path.relpath(p, root) + "\n").encode())
            if os.path.islink(p):
                h.update(os.readlink(p).encode())
            else:
                with open(p, "rb") as fh:
                    h.update(fh.read())
    return h.hexdigest()


@unittest.skipIf(shutil.which("git") is None, "git not available")
class InstallTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="skillkit-test-")).resolve()
        # fixture repo: real install.py + config, real tools when present (stubs fill gaps), fixture core
        cls.repo = cls.tmp / "repo"
        cls.repo.mkdir()
        shutil.copy2(REAL_REPO / "install.py", cls.repo / "install.py")
        shutil.copytree(REAL_REPO / "config", cls.repo / "config")
        # core/ is always a fixture (these tests check rendering, not the wording of the real rules)
        for sub, stubs in (("tools", STUB_TOOLS), ("core", STUB_CORE)):
            if sub == "tools" and (REAL_REPO / sub).is_dir():
                shutil.copytree(REAL_REPO / sub, cls.repo / sub)
            else:
                (cls.repo / sub).mkdir()
            for name, text in stubs.items():
                if not (cls.repo / sub / name).exists():
                    (cls.repo / sub / name).write_text(text, encoding="utf-8", newline="\n")
        # upstream: one skill, bare remote
        src = cls.tmp / "src"
        (src / "skills" / "demo").mkdir(parents=True)
        (src / "skills" / "demo" / "SKILL.md").write_text(
            "---\nname: demo\ndescription: Demo skill for tests.\n---\n# Demo\n", encoding="utf-8")
        git(["init", "-q"], src)
        git(["add", "-A"], src)
        git(["commit", "-q", "-m", "init"], src)
        cls.sha = git(["rev-parse", "HEAD"], src)
        cls.bare = cls.tmp / "remote.git"
        git(["clone", "-q", "--bare", str(src), str(cls.bare)], cls.tmp)
        cls.manifest = cls.tmp / "manifest.json"
        cls.manifest.write_text(json.dumps({"version": 1, "sources": [
            {"id": "demo", "path": "repos/demo", "url": str(cls.bare), "commit": cls.sha,
             "license": "MIT", "skills": 1}]}), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        self.case = Path(tempfile.mkdtemp(prefix="case-", dir=str(self.tmp)))
        self.home = self.case / "home"
        self.lib = self.home / "lib"
        (self.home / ".claude").mkdir(parents=True)
        (self.home / ".codex").mkdir()
        (self.home / ".cursor").mkdir()
        (self.home / ".gemini").mkdir()
        self.user_rules = "my own rule\n"
        (self.home / ".claude" / "CLAUDE.md").write_text(self.user_rules, encoding="utf-8", newline="\n")
        self.unrelated = {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo unrelated"}]}
        (self.home / ".claude" / "settings.json").write_text(
            json.dumps({"model": "x", "hooks": {"PreToolUse": [self.unrelated]}}), encoding="utf-8")
        (self.home / ".gemini" / "settings.json").write_text(json.dumps({"theme": "dark"}), encoding="utf-8")

    def run_install(self, *extra, manifest=None, expect=0):
        cmd = [sys.executable, "-I", str(self.repo / "install.py"), "--home", str(self.home),
               "--library", str(self.lib), "--manifest", str(manifest or self.manifest)] + list(extra)
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, expect, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def jload(self, *parts):
        return json.loads((self.home.joinpath(*parts)).read_text(encoding="utf-8"))

    # --- tests
    def test_clone_at_pinned_commit(self):
        self.run_install()
        dest = self.lib / "repos" / "demo"
        self.assertTrue((dest / "skills" / "demo" / "SKILL.md").exists())
        self.assertEqual(git(["rev-parse", "HEAD"], dest), self.sha)
        state = json.loads((self.lib / "_state.json").read_text(encoding="utf-8"))
        self.assertEqual(state["installed_commits"]["demo"], self.sha)
        self.assertEqual(sorted(state["agents"]), ["claude", "codex", "cursor", "gemini"])
        self.run_install()  # second run: already at commit, still fine
        self.assertEqual(git(["rev-parse", "HEAD"], dest), self.sha)

    def test_loose_skill_merged_on_first_run(self):
        loose = self.home / ".claude" / "skills" / "my-loose"
        loose.mkdir(parents=True)
        (loose / "SKILL.md").write_text("---\nname: my-loose\ndescription: d\n---\nbody\n", encoding="utf-8")
        self.run_install()
        self.assertTrue((self.lib / "local" / "my-loose" / "SKILL.md").exists())

    def test_rules_block_once_and_backup_once(self):
        self.run_install()
        claude = self.home / ".claude" / "CLAUDE.md"
        bak = claude.with_name("CLAUDE.md.skill-kit.bak")
        first = claude.read_text(encoding="utf-8")
        self.assertEqual(first.count(START), 1)
        self.assertEqual(first.count(END), 1)
        self.assertIn("my own rule", first)
        self.assertIn("claude only line", first)
        self.assertNotIn("{LIBRARY}", first)
        self.assertIn(str(self.lib), first)
        self.assertEqual(bak.read_text(encoding="utf-8"), self.user_rules)
        self.run_install()
        second = claude.read_text(encoding="utf-8")
        self.assertEqual(second, first)
        self.assertEqual(second.count(START), 1)
        self.assertEqual(bak.read_text(encoding="utf-8"), self.user_rules)
        codex = (self.home / ".codex" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual(codex.count(START), 1)
        self.assertNotIn("claude only line", codex)
        self.assertIn("gpt-6-luna", codex)

    def test_cursor_user_rules_written(self):
        self.run_install()
        f = self.lib / "cursor-user-rules.md"
        self.assertTrue(f.exists())
        text = f.read_text(encoding="utf-8")
        self.assertIn("composer-2.5", text)
        self.assertNotIn("claude only line", text)
        self.assertFalse((self.home / ".cursor" / "AGENTS.md").exists())

    def test_hooks_once_and_unrelated_kept(self):
        for _ in range(2):
            self.run_install()
        s = self.jload(".claude", "settings.json")
        self.assertEqual(s["model"], "x")
        self.assertIn(self.unrelated, s["hooks"]["PreToolUse"])
        dump = json.dumps(s)
        self.assertNotIn("session-digest", dump)
        self.assertNotIn("SessionStart", s["hooks"])
        self.assertEqual(dump.count("/_tools/check-task-log.py"), 2)  # PreToolUse + SubagentStop
        self.assertTrue(any(g.get("matcher") == "SubagentHandback" for g in s["hooks"]["PreToolUse"]))
        self.assertEqual(len(s["hooks"]["SubagentStop"]), 1)
        self.assertFalse((self.home / ".codex" / "hooks.json").exists())
        gem = self.jload(".gemini", "settings.json")
        self.assertEqual(gem, {"theme": "dark"})
        cur = self.jload(".cursor", "hooks.json")
        self.assertEqual(cur["version"], 1)
        self.assertEqual(len(cur["hooks"]["sessionStart"]), 1)
        self.assertIn("/_tools/cursor-context.py", cur["hooks"]["sessionStart"][0]["command"])
        self.assertTrue((self.home / ".claude" / "settings.json.skill-kit.bak").exists())

    def test_tier1_missing_sources_skipped_cleanly(self):
        out = self.run_install()
        self.assertIn("skipped (source missing)", out)
        self.assertFalse((self.home / ".claude" / "skills" / "caveman").exists())

    def test_tier1_link_and_keep_real_folder_and_uninstall(self):
        cave = self.lib / "repos" / "caveman" / "skills" / "caveman"
        cave.mkdir(parents=True)
        (cave / "SKILL.md").write_text("---\nname: caveman\ndescription: x\n---\n", encoding="utf-8")
        karp = self.lib / "repos" / "andrej-karpathy-skills" / "skills" / "karpathy-guidelines"
        karp.mkdir(parents=True)
        (karp / "SKILL.md").write_text("---\nname: karpathy-guidelines\ndescription: x\n---\n", encoding="utf-8")
        real = self.home / ".claude" / "skills" / "karpathy-guidelines"
        real.mkdir(parents=True)
        (real / "SKILL.md").write_text("mine", encoding="utf-8")
        out = self.run_install()
        link = self.home / ".claude" / "skills" / "caveman"
        self.assertTrue((link / "SKILL.md").exists())
        self.assertEqual((real / "SKILL.md").read_text(encoding="utf-8"), "mine")
        self.assertIn("kept existing: karpathy-guidelines", out)
        # uninstall
        self.run_install("--uninstall")
        self.assertFalse(os.path.lexists(link))
        self.assertTrue(real.is_dir())
        claude = (self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertNotIn(START, claude)
        self.assertEqual(claude, self.user_rules)
        s = self.jload(".claude", "settings.json")
        self.assertEqual(s["hooks"], {"PreToolUse": [self.unrelated]})
        self.assertNotIn("cursor-context", json.dumps(self.jload(".cursor", "hooks.json")))
        self.assertEqual(self.jload(".gemini", "settings.json")["theme"], "dark")
        self.assertTrue((self.lib / "repos" / "demo" / "skills" / "demo" / "SKILL.md").exists())
        self.assertTrue((self.lib / "_state.json").exists())

    def test_dry_run_changes_nothing(self):
        before = tree_hash(self.home)
        out = self.run_install("--dry-run")
        self.assertEqual(tree_hash(self.home), before)
        self.assertFalse(self.lib.exists())
        self.assertIn("[dry-run]", out)
        self.run_install("--dry-run", "--uninstall")
        self.assertEqual(tree_hash(self.home), before)

    def test_dry_run_after_install_changes_nothing(self):
        self.run_install()
        before = tree_hash(self.home)
        self.run_install("--dry-run", "--update")
        self.run_install("--dry-run", "--uninstall")
        self.assertEqual(tree_hash(self.home), before)

    def test_failed_clone_exit_code_and_others_continue(self):
        bad = self.case / "bad.json"
        bad.write_text(json.dumps({"version": 1, "sources": [
            {"id": "nope", "path": "repos/nope", "url": str(self.case / "does-not-exist.git"),
             "commit": "0" * 40, "license": "MIT", "skills": 0},
            {"id": "demo", "path": "repos/demo", "url": str(self.bare), "commit": self.sha,
             "license": "MIT", "skills": 1}]}), encoding="utf-8")
        out = self.run_install(manifest=bad, expect=1)
        self.assertIn("FAILED nope", out)
        self.assertTrue((self.lib / "repos" / "demo" / "skills" / "demo" / "SKILL.md").exists())
        self.assertEqual((self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8").count(START), 1)

    def test_model_override_and_agent_selection(self):
        self.run_install("--agents", "claude", "--model-light", "tiny", "--model-heavy", "big")
        text = (self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("tiny / big", text)
        self.assertFalse((self.home / ".codex" / "AGENTS.md").exists())

    # --- zero-touch tests
    def test_no_caveman_drops_caveman_everywhere(self):
        for rel in ("caveman/skills/caveman", "andrej-karpathy-skills/skills/karpathy-guidelines"):
            d = self.lib / "repos" / rel
            d.mkdir(parents=True)
            (d / "SKILL.md").write_text("---\nname: x\ndescription: x\n---\n", encoding="utf-8")
        self.run_install("--no-caveman", "--yes")
        for f in (self.home / ".claude" / "CLAUDE.md", self.home / ".codex" / "AGENTS.md",
                  self.lib / "cursor-user-rules.md", self.lib / "_tools" / "tier1-rules.md"):
            text = f.read_text(encoding="utf-8")
            self.assertNotIn("caveman rules line", text, f)
            self.assertNotIn("caveman digest line", text, f)
        self.assertFalse(os.path.lexists(self.home / ".claude" / "skills" / "caveman"))
        self.assertTrue((self.home / ".claude" / "skills" / "karpathy-guidelines" / "SKILL.md").exists())
        self.assertFalse(json.loads((self.lib / "_state.json").read_text(encoding="utf-8"))["caveman"])
        self.run_install("--update")  # keeps the choice
        self.assertNotIn("caveman rules line", (self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))
        self.assertFalse(os.path.lexists(self.home / ".claude" / "skills" / "caveman"))

    def test_caveman_on_by_default(self):
        self.run_install()
        text = (self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("caveman rules line", text)
        self.assertIn("caveman digest line", text)

    def test_digest_inline_in_every_rules_block(self):
        (self.home / ".gemini" / "config").mkdir()
        self.run_install("--agents", "all")
        files = [self.home / ".claude" / "CLAUDE.md", self.home / ".codex" / "AGENTS.md",
                 self.home / ".gemini" / "GEMINI.md", self.home / ".gemini" / "config" / "rules" / "skill-kit.md",
                 self.lib / "cursor-user-rules.md"]
        for f in files:
            text = f.read_text(encoding="utf-8")
            self.assertEqual(text.count("# Tier 1 digest (always on)"), 1, f)
            self.assertLess(text.index("Rules for"), text.index("# Tier 1 digest (always on)"), f)
            self.assertIn("Tier 1 digest. Library", text.split("# Tier 1 digest (always on)")[1], f)

    def test_no_session_start_hooks_and_old_ones_removed(self):
        old = 'python -I "C:/old/lib/_tools/session-digest.py"'
        sf = self.home / ".claude" / "settings.json"
        sf.write_text(json.dumps({"hooks": {
            "SessionStart": [{"hooks": [{"type": "command", "command": old}]}],
            "PreToolUse": [self.unrelated]}}), encoding="utf-8")
        (self.home / ".codex" / "hooks.json").write_text(json.dumps({"hooks": {
            "SessionStart": [{"hooks": [{"type": "command", "command": old}]}]}}), encoding="utf-8")
        (self.home / ".gemini" / "settings.json").write_text(json.dumps({"theme": "dark", "hooks": {
            "SessionStart": [{"hooks": [{"name": "skill-kit-digest", "type": "command", "command": old}]}]}}),
            encoding="utf-8")
        (self.home / ".cursor" / "hooks.json").write_text(json.dumps({"version": 1, "hooks": {
            "sessionStart": [{"command": old}, {"command": "echo mine"}]}}), encoding="utf-8")
        ag = self.home / ".gemini" / "config"
        ag.mkdir()
        (ag / "hooks.json").write_text(json.dumps({"skill-kit-digest": {"SessionStart": [{"command": old}]}}),
                                       encoding="utf-8")
        self.run_install("--agents", "all")
        for parts in ((".claude", "settings.json"), (".codex", "hooks.json"), (".gemini", "settings.json"),
                      (".gemini", "config", "hooks.json")):
            self.assertNotIn("session-digest", json.dumps(self.jload(*parts)), parts)
        self.assertNotIn("SessionStart", self.jload(".claude", "settings.json")["hooks"])
        self.assertIn(self.unrelated, self.jload(".claude", "settings.json")["hooks"]["PreToolUse"])
        self.assertEqual(self.jload(".gemini", "settings.json"), {"theme": "dark"})
        cmds = [h["command"] for h in self.jload(".cursor", "hooks.json")["hooks"]["sessionStart"]]
        self.assertEqual(len(cmds), 2)
        self.assertIn("echo mine", cmds)
        self.assertTrue(any("/_tools/cursor-context.py" in c for c in cmds))
        self.assertFalse(any("session-digest" in c for c in cmds))

    def test_hook_command_uses_absolute_interpreter(self):
        self.run_install()
        exe = Path(sys.executable).as_posix()
        cmd = self.jload(".claude", "settings.json")["hooks"]["SubagentStop"][0]["hooks"][0]["command"]
        self.assertTrue(cmd.startswith('"%s" -I "' % exe), cmd)
        cur = self.jload(".cursor", "hooks.json")["hooks"]["sessionStart"][0]["command"]
        self.assertIn('"%s" -I "' % exe, cur)
        self.assertEqual(cur.startswith("& "), os.name == "nt")

    def test_cursor_context_tool_prints_rules_json(self):
        self.run_install()
        tool = self.lib / "_tools" / "cursor-context.py"
        r = subprocess.run([sys.executable, "-I", str(tool)], input="{}", capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        data = json.loads(r.stdout)
        self.assertEqual(data["additional_context"],
                         (self.lib / "cursor-user-rules.md").read_text(encoding="utf-8"))
        (self.lib / "cursor-user-rules.md").unlink()
        r = subprocess.run([sys.executable, "-I", str(tool)], input="", capture_output=True, text=True)
        self.assertEqual((r.returncode, json.loads(r.stdout)), (0, {}))

    def test_fallback_when_pinned_commit_missing(self):
        m = self.case / "fb.json"
        m.write_text(json.dumps({"version": 1, "sources": [
            {"id": "demo", "path": "repos/demo", "url": str(self.bare), "commit": "1" * 40,
             "license": "MIT", "skills": 1}]}), encoding="utf-8")
        out = self.run_install(manifest=m)
        self.assertRegex(out, r"fallback demo: pinned commit unavailable, using \S+ %s" % self.sha[:10])
        self.assertEqual(git(["rev-parse", "HEAD"], self.lib / "repos" / "demo"), self.sha)
        state = json.loads((self.lib / "_state.json").read_text(encoding="utf-8"))
        self.assertTrue(state["unpinned"]["demo"]["unpinned"])
        self.assertTrue(state["unpinned"]["demo"]["reason"])
        self.run_install()  # a good pin later clears the mark
        state = json.loads((self.lib / "_state.json").read_text(encoding="utf-8"))
        self.assertNotIn("demo", state["unpinned"])

    def test_progress_lines_and_kit_rendered_without_placeholders(self):
        out = self.run_install("--agents", "all")
        self.assertIn("[1/1] ok demo", out)
        self.assertIn("rules file: %s" % (self.home / ".claude" / "CLAUDE.md"), out)
        for f in (self.home / ".claude" / "CLAUDE.md", self.home / ".codex" / "AGENTS.md",
                  self.lib / "cursor-user-rules.md", self.lib / "_tools" / "tier1-rules.md",
                  self.lib / "_templates" / "task.md"):
            text = f.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"\{[A-Z_]+\}", f)
        self.assertIn("Kit: %s%sinstall.py" % (self.repo, os.sep),
                      (self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_real_core_templates_render_clean(self):
        real = self.case / "realrepo"
        shutil.copytree(REAL_REPO / "core", real / "core")
        shutil.copytree(REAL_REPO / "config", real / "config")
        shutil.copytree(REAL_REPO / "tools", real / "tools")
        shutil.copy2(REAL_REPO / "install.py", real / "install.py")
        cmd = [sys.executable, "-I", str(real / "install.py"), "--home", str(self.home),
               "--library", str(self.lib), "--skip-clone", "--agents", "all"]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = (self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"\{[A-Z_]+\}")
        self.assertIn("# Tier 1 digest (always on)", text)
        self.assertIn("%s%sinstall.py" % (real, os.sep), text)
        self.assertIn("## caveman", text)
        r = subprocess.run(cmd + ["--no-caveman"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        text = (self.home / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertNotIn("## caveman", text)
        self.assertNotIn("Reply to the user in caveman style", text)


if __name__ == "__main__":
    unittest.main()
