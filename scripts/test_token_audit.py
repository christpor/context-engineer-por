#!/usr/bin/env python3
"""Unit tests for token_audit.py doctor checks. Stdlib only."""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import token_audit as ta


class DoctorChecksTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="doctor_test_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write(self, rel, content):
        fp = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, "w", encoding="utf-8") as f:
            f.write(content)
        return fp

    def test_byte_budget_flags_over_32kib(self):
        self._write("AGENTS.md", "x" * 20000)
        self._write("pkg/AGENTS.md", "y" * 15000)
        issues = []
        ta._check_byte_budget(self.tmp, issues, max_bytes=32768)
        self.assertTrue(any("FAIL" in i and "32768" in i for i in issues))

    def test_byte_budget_ok_under_cap(self):
        self._write("AGENTS.md", "x" * 100)
        issues = []
        ta._check_byte_budget(self.tmp, issues, max_bytes=32768)
        self.assertFalse(any(i.startswith("[FAIL]") for i in issues))

    def test_byte_budget_ignores_unrelated_siblings(self):
        # Two separate projects under one folder, each individually fine — must NOT be summed.
        self._write("repoA/AGENTS.md", "a" * 20000)
        self._write("repoB/AGENTS.md", "b" * 20000)
        issues = []
        ta._check_byte_budget(self.tmp, issues, max_bytes=32768)
        self.assertEqual([i for i in issues if i.startswith("[FAIL]")], [])

    def test_unlinked_module_detected(self):
        self._write("SKILL.md", "# Router\nSee modules/01-a.md for setup.")
        self._write("modules/01-a.md", "linked")
        self._write("modules/02-orphan.md", "not linked anywhere")
        issues = []
        ta._check_unlinked_modules(self.tmp, issues)
        self.assertTrue(any("02-orphan.md" in i for i in issues))
        self.assertFalse(any("01-a.md" in i for i in issues))

    def test_personal_brain_leak_detected_in_client_repo(self):
        self._write("AGENT.md", "Load christpor_identity.md for tone.")
        issues = []
        ta._check_personal_brain_leak(self.tmp, issues)
        self.assertTrue(any("FAIL" in i for i in issues))

    def test_personal_brain_leak_skipped_in_own_repo(self):
        real_repo = os.path.join(self.tmp, "christpor_agent_skills")
        self._write("christpor_agent_skills/AGENT.md", "Load christpor_identity.md for tone.")
        issues = []
        ta._check_personal_brain_leak(real_repo, issues)
        self.assertEqual(issues, [])


    def test_todo_verify_runs_from_repo_root_not_todo_dir(self):
        # The task file lives in a subfolder; its verify path is relative to the git repo root,
        # matching how a developer actually runs it — this is the exact bug Christ's question caught.
        os.makedirs(os.path.join(self.tmp, ".git"))
        self._write("target.txt", "hello")
        self._write("sub/TODO.md", "- [x] T1: check | file: x | verify: `test -f target.txt`\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertFalse(any(i.startswith("[FAIL]") for i in issues),
                          "verify path is relative to repo root, must resolve correctly from there")

    def test_todo_open_task_is_note_not_fail(self):
        self._write("TODO.md", "- [ ] T1: build the thing | file: x.py | verify: `pytest x.py`\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertFalse(any(i.startswith("[FAIL]") for i in issues))
        self.assertTrue(any("T1" in i and "in-progress" in i for i in issues))

    def test_todo_done_without_verify_fails(self):
        self._write("TODO.md", "- [x] T1: did the thing | file: x.py\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertTrue(any(i.startswith("[FAIL]") and "no verify" in i for i in issues))

    def test_todo_done_with_passing_verify_no_fail(self):
        self._write("TODO.md", "- [x] T1: sanity | file: x | verify: `python3 -m unittest -h`\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertFalse(any(i.startswith("[FAIL]") for i in issues))

    def test_todo_done_with_failing_verify_fails(self):
        self._write("TODO.md", "- [x] T1: broken | file: x | verify: `test -f /nonexistent/path/xyz`\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertTrue(any(i.startswith("[FAIL]") and "regressed" in i for i in issues))

    def test_todo_unsafe_verify_never_executed(self):
        marker = os.path.join(self.tmp, "should_not_exist.txt")
        self._write("TODO.md", f"- [x] T1: danger | file: x | verify: `touch {marker} && rm -rf /tmp/nope`\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertFalse(os.path.exists(marker), "unsafe verify command must never be executed")
        self.assertTrue(any("not auto-run" in i for i in issues))

    def test_todo_safe_chain_with_double_ampersand_runs(self):
        self._write("TODO.md", "- [x] T1: chain | file: x | verify: `grep -q import token_audit.py && grep -q import token_audit.py`\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        # both halves are grep-prefixed and safe -> should be executed, not just noted
        self.assertFalse(any("not in the safe-to-auto-run allowlist" in i for i in issues))

    def test_todo_semicolon_smuggling_blocked(self):
        marker = os.path.join(self.tmp, "smuggled.txt")
        self._write("TODO.md", f"- [x] T1: smuggle | file: x | verify: `grep -q x token_audit.py ; touch {marker}`\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertFalse(os.path.exists(marker), "semicolon-chained command must never be executed")
        self.assertTrue(any("not auto-run" in i for i in issues))

    def test_todo_and_chain_with_unsafe_half_blocked(self):
        marker = os.path.join(self.tmp, "and_chain.txt")
        self._write("TODO.md", f"- [x] T1: mixed | file: x | verify: `grep -q x token_audit.py && touch {marker}`\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertFalse(os.path.exists(marker), "an && chain with an unsafe second command must never run")
        self.assertTrue(any("not auto-run" in i for i in issues))

    def test_todo_blocked_task_surfaces_as_note(self):
        self._write("TODO.md", "- [!] T1: stuck | blocked: waiting on API key\n")
        issues = []
        ta._check_todo_integrity(self.tmp, issues)
        self.assertFalse(any(i.startswith("[FAIL]") for i in issues))
        self.assertTrue(any("blocked" in i.lower() for i in issues))


if __name__ == "__main__":
    unittest.main()
