#!/usr/bin/env python3
"""Token-budget instrument for context-engineer-por. Stdlib only, no network, no deps.

Closes the gap flagged in pushback review: rules like "keep AGENT.md under 100 lines"
or "summary must be <=20% of what it replaced" are unenforceable without something that
actually counts. This gives you a number to check against instead of a guess.

Token estimate uses the standard ~4 chars/token heuristic (no live Claude tokenizer
available locally) -- good enough for budget flags, not billing-accurate.
"""
import argparse
import json
import os
import re
import subprocess
import sys

CHARS_PER_TOKEN = 4

ROUTER_NAMES = {"CLAUDE.md", ".cursorrules", ".windsurfrules", "copilot-instructions.md", "AGENTS.md", "GEMINI.md"}
BRAIN_NAMES = {"AGENT.md"}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "test_venv", ".archive", "__pycache__"}


def read_stats(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
    words = len(text.split())
    chars = len(text)
    tokens_est = chars // CHARS_PER_TOKEN
    return {"lines": lines, "words": words, "chars": chars, "tokens_est": tokens_est}


def budget_for(filename):
    if filename in ROUTER_NAMES:
        return 50, "Router File"
    if filename in BRAIN_NAMES:
        return 100, "Agent Brain"
    if filename == "SKILL.md":
        return 500, "Skill file (global CLAUDE.md cap)"
    return None, None


def cmd_audit(args):
    root = args.path
    flagged = 0
    scanned = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            limit, label = budget_for(fn)
            if limit is None:
                continue
            fp = os.path.join(dirpath, fn)
            stats = read_stats(fp)
            scanned += 1
            status = "OVER" if stats["lines"] > limit else "ok"
            if status == "OVER":
                flagged += 1
            print(f"[{status:4s}] {fp}  ({label}, limit {limit})  "
                  f"lines={stats['lines']} words={stats['words']} tokens~{stats['tokens_est']}")
    print(f"\nScanned {scanned} budget-tracked file(s), {flagged} over limit.")
    if flagged:
        sys.exit(1)


def cmd_summary_check(args):
    orig = read_stats(args.original)
    summ = read_stats(args.summary)
    ratio = summ["words"] / orig["words"] if orig["words"] else 0
    cap = args.max_ratio
    status = "PASS" if ratio <= cap else "FAIL"
    print(f"original: {orig['words']} words (~{orig['tokens_est']} tokens)")
    print(f"summary:  {summ['words']} words (~{summ['tokens_est']} tokens)")
    print(f"ratio:    {ratio:.2%}  (cap {cap:.0%})  -> {status}")
    if status == "FAIL":
        sys.exit(1)


def cmd_profile_check(args):
    """Fail when model-profile rows age past --max-days: stale numbers = silent wrong guidance."""
    import datetime
    import re
    default = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "00-model-profiles.md")
    path = args.table or os.path.normpath(default)
    today = datetime.date.today()
    stale = checked = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.startswith("|") or "---" in line or line.lower().startswith("| model"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            m = re.search(r"\d{4}-\d{2}-\d{2}", cells[-1]) if cells else None
            if not m:
                continue
            checked += 1
            age = (today - datetime.date.fromisoformat(m.group())).days
            if age > args.max_days:
                stale += 1
                print(f"[STALE] {cells[0]}: last-verified {m.group()} ({age}d > {args.max_days}d) -> re-verify at provider docs")
            else:
                print(f"[ok   ] {cells[0]}: verified {age}d ago")
    print(f"\nChecked {checked} model row(s), {stale} stale.")
    if stale or not checked:
        sys.exit(1)


def _skill_root():
    return os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def _iter_files(root, names=None, suffix=None):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if names and fn not in names:
                continue
            if suffix and not fn.endswith(suffix):
                continue
            yield os.path.join(dirpath, fn)


def _check_vault_path(root, issues):
    """SKILL.md/modules must describe the vault path brain-log actually writes to, not a guess.
    Skips TODO.md/CHANGELOG.md — those narrate history/fixes, not live doc claims."""
    import re
    brain_log = os.path.expanduser("~/.local/bin/brain-log")
    real_vault = None
    if os.path.isfile(brain_log):
        with open(brain_log, "r", encoding="utf-8", errors="ignore") as f:
            m = re.search(r'VAULT_DIR\s*=\s*"([^"]+)"', f.read())
            if m:
                real_vault = m.group(1)
    if not real_vault:
        issues.append("[WARN] could not read VAULT_DIR from ~/.local/bin/brain-log — skipping vault path check")
        return
    for fp in _iter_files(root, suffix=".md"):
        if os.path.basename(fp) in ("TODO.md", "CHANGELOG.md"):
            continue
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        for m in re.finditer(r"`?(~/\.agents/memory[^`\s]*)`?", text):
            if not real_vault.replace(os.path.expanduser("~"), "~").startswith(m.group(1).split("/timeline")[0].split("/TIMELINE")[0].rstrip("/*")):
                issues.append(f"[FAIL] {fp}: claims vault at '{m.group(1)}' but brain-log writes to '{real_vault}'")


def _check_byte_budget(root, issues, max_bytes=32768):
    """Codex concatenates AGENTS.md root->cwd for ONE project tree and silently truncates past
    32KiB (verified: codex_agents docs). Groups by contiguous ancestor chains so unrelated
    sibling subprojects (e.g. two separate repos under one folder) aren't summed together."""
    all_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fn in filenames:
            if fn in ("AGENTS.md", "AGENT.md"):
                fp = os.path.join(dirpath, fn)
                all_files.append((os.path.abspath(fp), os.path.getsize(fp)))
    by_dir = {os.path.dirname(fp): (fp, sz) for fp, sz in all_files}
    reported = set()
    for fp, sz in all_files:
        if fp in reported:
            continue
        chain = [(fp, sz)]
        d = os.path.dirname(fp)
        while True:
            parent = os.path.dirname(d)
            if parent == d or len(parent) < len(os.path.abspath(root)):
                break
            d = parent
            if d in by_dir and by_dir[d][0] not in [c[0] for c in chain]:
                chain.append(by_dir[d])
        if len(chain) == 1:
            continue  # a lone AGENTS.md with no ancestor chain isn't a concatenation risk
        total = sum(s for _, s in chain)
        for cfp, _ in chain:
            reported.add(cfp)
        if total > max_bytes:
            issues.append(f"[FAIL] project tree ending at {fp}: combined AGENTS.md/AGENT.md = {total}B > {max_bytes}B — Codex-style harnesses will silently truncate")
            for cfp, csz in sorted(chain, key=lambda c: len(c[0])):
                issues.append(f"        {cfp}: {csz}B")


def _check_unlinked_modules(root, issues):
    """Every modules/*.md and references/*.md should be reachable from SKILL.md's router table."""
    skill_md = os.path.join(root, "SKILL.md")
    if not os.path.isfile(skill_md):
        return
    with open(skill_md, "r", encoding="utf-8", errors="ignore") as f:
        skill_text = f.read()
    for sub in ("modules", "references"):
        d = os.path.join(root, sub)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            if not fn.endswith(".md"):
                continue
            if fn not in skill_text:
                issues.append(f"[FAIL] {sub}/{fn} not referenced anywhere in SKILL.md — dead file or missing router row")


def _check_personal_brain_leak(root, issues):
    """Client/project repos must never reference the personal identity vault — trust + legal boundary."""
    import re
    banned = re.compile(r"christpor_identity\.md|decision_profile\.md|\.private/")
    root_name = os.path.basename(os.path.normpath(root))
    if root_name == "christpor_agent_skills":
        return  # this IS the personal brain repo, self-references are expected
    for fp in _iter_files(root, suffix=".md"):
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        if banned.search(text):
            issues.append(f"[FAIL] {fp}: references personal-brain files — must not leak into a non-personal repo")


def _find_repo_root(start_dir):
    """Walk up to the nearest .git ancestor — TODO.md verify commands are written relative to
    the repo root (how a developer actually runs them), not to the TODO.md's own folder."""
    d = os.path.abspath(start_dir)
    while True:
        if os.path.isdir(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return start_dir  # no .git found, fall back to original dir rather than guess wrong
        d = parent


def _check_todo_integrity(root, issues):
    """Read-only TODO.md audit — never runs a verify command with side effects.
    Catches the exact risk flagged: an agent silently treating an unfinished/in-flight
    task as done, or 'fixing' something mid-flight without saying so first.
    Only auto-runs verify commands that are provably read-only (test/build/lint/grep/wc/curl
    GET-style checks with no redirection). Anything else is flagged for you to check by hand —
    never executed automatically."""
    import re
    import subprocess
    SAFE_VERIFY_PREFIXES = ("python3 -m unittest", "pytest", "npm test", "npm run test",
                            "cargo test", "go test", "tsc", "npm run build", "grep ", "wc ",
                            "curl -s", "curl --silent", "ls ", "test -f", "test -d", "! grep",
                            "python3 context-engineer-por/scripts/token_audit.py",
                            "python3 scripts/token_audit.py")
    UNSAFE_MARKERS = (">", ">>", "rm ", "git push", "git reset", "git clean", "DROP ", "DELETE ",
                       "docker rm", "kubectl delete", "|")

    def _is_safe_command(cmd):
        """A single safe-prefixed command, or a chain of them joined only by && (never ; or |,
        both of which can smuggle in a second unrelated/unsafe command)."""
        if any(u in cmd for u in UNSAFE_MARKERS) or ";" in cmd:
            return False
        parts = [p.strip() for p in cmd.split("&&")]
        return all(any(p.startswith(pfx) for pfx in SAFE_VERIFY_PREFIXES) for p in parts)
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        if "TODO.md" not in filenames:
            continue
        fp = os.path.join(dirpath, "TODO.md")
        run_cwd = _find_repo_root(dirpath)
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        for lineno, line in enumerate(lines, 1):
            m = re.match(r"\s*-\s*\[([ x!])\]\s*(T\d+)?:?\s*(.*)", line)
            if not m:
                continue
            mark, tid, rest = m.group(1), m.group(2) or "?", m.group(3)
            vmatch = re.search(r"verify:\s*`([^`]+)`", rest)
            if mark == "x" and not vmatch:
                issues.append(f"[FAIL] {fp}:{lineno}: {tid} marked done [x] but has no verify: command — cannot confirm it's actually done, not auto-fixing this")
                continue
            if mark == "x" and vmatch:
                cmd = vmatch.group(1)
                if not _is_safe_command(cmd):
                    issues.append(f"[NOTE] {fp}:{lineno}: {tid} verify command not in the safe-to-auto-run allowlist, not auto-run — check by hand: {cmd}")
                    continue
                try:
                    r = subprocess.run(cmd, shell=True, cwd=run_cwd, capture_output=True,
                                        timeout=30, text=True)
                    if r.returncode != 0:
                        issues.append(f"[FAIL] {fp}:{lineno}: {tid} marked done [x] but verify command now fails (exit {r.returncode}) — task may have regressed or was never actually done: {cmd}")
                except Exception as e:
                    issues.append(f"[NOTE] {fp}:{lineno}: {tid} verify command could not be run here ({e}) — check by hand: {cmd}")
            if mark == " ":
                issues.append(f"[NOTE] {fp}:{lineno}: {tid} still open/in-progress — do not treat as done, do not silently modify without saying so: {rest.strip()[:100]}")
            if mark == "!":
                issues.append(f"[NOTE] {fp}:{lineno}: {tid} explicitly blocked — read the block reason before touching this area: {rest.strip()[:100]}")


def cmd_doctor(args):
    root = os.path.abspath(args.path)
    issues = []
    _check_vault_path(root, issues)
    _check_byte_budget(root, issues)
    _check_unlinked_modules(root, issues)
    _check_personal_brain_leak(root, issues)
    _check_todo_integrity(root, issues)
    fails = [i for i in issues if i.startswith("[FAIL]")]
    notes = [i for i in issues if i.startswith("[NOTE]")]
    others = [i for i in issues if i not in fails and i not in notes]
    for i in fails + notes + others:
        print(i)
    print(f"\ndoctor: {len(fails)} FAIL, {len(notes)} NOTE (in-progress/blocked/manual-check, not failures), {len(others)} other on {root}")
    if fails:
        sys.exit(1)


def _get_git_info(root):
    try:
        branch = subprocess.check_output(["git", "-C", root, "branch", "--show-current"], stderr=subprocess.DEVNULL, timeout=2).decode().strip() or "detached"
        commit = subprocess.check_output(["git", "-C", root, "rev-parse", "--short", "HEAD"], stderr=subprocess.DEVNULL, timeout=2).decode().strip() or "none"
        status = subprocess.check_output(["git", "-C", root, "status", "--porcelain"], stderr=subprocess.DEVNULL, timeout=2).decode().strip()
        dirty_count = len(status.splitlines()) if status else 0
        return {"branch": branch, "commit": commit, "dirty_count": dirty_count}
    except Exception:
        return {"branch": "non-git", "commit": "none", "dirty_count": 0}


def _get_active_task(root):
    todo_path = os.path.join(root, "TODO.md")
    if not os.path.isfile(todo_path):
        return "none"
    try:
        with open(todo_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        in_progress = None
        first_open = None
        for line in lines:
            if re.match(r"^\s*-\s*\[~\]\s*T\d+:", line) and not in_progress:
                in_progress = line.strip().lstrip("- [~]").strip()
            elif re.match(r"^\s*-\s*\[ \]\s*T\d+:", line) and not first_open:
                first_open = line.strip().lstrip("- [ ]").strip()
        return in_progress or first_open or "none"
    except Exception:
        return "none"


def format_anchor(root):
    git_info = _get_git_info(root)
    active_task = _get_active_task(root)
    out = [
        "---",
        "anchor:",
        f"  branch: {git_info['branch']} ({git_info['commit']})",
        f"  dirty_files: {git_info['dirty_count']}",
        f"  task: {active_task}",
        "---"
    ]
    return "\n".join(out)


def cmd_anchor(args):
    root = os.path.abspath(args.path)
    output = format_anchor(root)
    print(output)


def handle_circuit_breaker(root, record_fail=None, record_pass=None, record_edit=None, record_verified=False, reset=False, max_fails=3, max_edits=5):
    scratch_dir = os.path.join(root, ".scratchpad")
    os.makedirs(scratch_dir, exist_ok=True)
    state_file = os.path.join(scratch_dir, "circuit_breaker.json")

    state = {"fails": {}, "edits": {}}
    if os.path.isfile(state_file):
        try:
            with open(state_file, "r", encoding="utf-8") as f:
                state = json.load(f)
                if "fails" not in state: state["fails"] = {}
                if "edits" not in state: state["edits"] = {}
        except Exception:
            state = {"fails": {}, "edits": {}}

    if reset:
        state = {"fails": {}, "edits": {}}

    if record_pass:
        state["fails"].pop(record_pass, None)

    if record_fail:
        state["fails"][record_fail] = state["fails"].get(record_fail, 0) + 1

    if record_edit:
        norm_file = os.path.relpath(record_edit, root) if os.path.isabs(record_edit) else record_edit
        state["edits"][norm_file] = state["edits"].get(norm_file, 0) + 1

    if record_verified:
        state["edits"] = {}

    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)

    triggered = []
    for tid, count in state.get("fails", {}).items():
        if count >= max_fails:
            triggered.append(f"Task {tid} failed {count} consecutive times (limit {max_fails}). STOP looping. Research the blocker or ask user.")

    for fpath, count in state.get("edits", {}).items():
        if count >= max_edits:
            triggered.append(f"File {fpath} edited {count} times without passing verify (limit {max_edits}). STOP thrashing. Run verify or re-read requirements.")

    if triggered:
        msg = "[CIRCUIT BREAKER TRIGGERED]\n" + "\n".join(f"- {t}" for t in triggered)
        return False, msg

    max_f = max(state["fails"].values()) if state["fails"] else 0
    max_e = max(state["edits"].values()) if state["edits"] else 0
    msg = f"circuit_breaker: OK (consecutive failures: {max_f}/{max_fails}, max file edits: {max_e}/{max_edits})"
    return True, msg


def cmd_circuit_breaker(args):
    root = os.path.abspath(args.path)
    ok, msg = handle_circuit_breaker(
        root=root,
        record_fail=args.record_fail,
        record_pass=args.record_pass,
        record_edit=args.record_edit,
        record_verified=args.record_verified,
        reset=args.reset
    )
    print(msg)
    if not ok:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Token-budget instrument for context-engineer-por")
    sub = parser.add_subparsers(dest="command")

    p_audit = sub.add_parser("audit", help="Scan a project for router/brain/skill files over their line budget")
    p_audit.add_argument("path", nargs="?", default=".", help="Root path to scan (default: current dir)")

    p_check = sub.add_parser("summary-check", help="Verify a compressed summary stays within budget of the original")
    p_check.add_argument("original", help="Path to the original (pre-compression) content")
    p_check.add_argument("summary", help="Path to the summary file")
    p_check.add_argument("--max-ratio", type=float, default=0.20, help="Max summary/original word ratio (default 0.20)")

    p_prof = sub.add_parser("profile-check", help="Flag model-profile table rows whose last-verified date has aged out")
    p_prof.add_argument("--table", default=None, help="Path to 00-model-profiles.md (default: sibling references/)")
    p_prof.add_argument("--max-days", type=int, default=90, help="Max age in days before a row is stale (default 90)")

    p_doctor = sub.add_parser("doctor", help="Run all drift/leak/budget checks a weaker model can't judge for itself")
    p_doctor.add_argument("path", nargs="?", default=".", help="Skill or project root to check (default: current dir)")

    p_anchor = sub.add_parser("anchor", help="Emit ultra-dense (<50 token) live state anchor for session startup")
    p_anchor.add_argument("path", nargs="?", default=".", help="Project root to inspect (default: current dir)")

    for cb_name in ("circuit-breaker", "circuit_breaker"):
        p_cb = sub.add_parser(cb_name, help="Enforce 3-strike failure and 5-edit thrash limits to kill runaway loops")
        p_cb.add_argument("path", nargs="?", default=".", help="Project root (default: current dir)")
        p_cb.add_argument("--record-fail", help="Record a verification failure on task ID")
        p_cb.add_argument("--record-pass", help="Record verification pass on task ID (clears fail count)")
        p_cb.add_argument("--record-edit", help="Record an edit to a file path")
        p_cb.add_argument("--record-verified", action="store_true", help="Clear file edit counters on green verify")
        p_cb.add_argument("--reset", action="store_true", help="Reset all circuit breaker counters")

    args = parser.parse_args()
    if args.command == "audit":
        cmd_audit(args)
    elif args.command == "summary-check":
        cmd_summary_check(args)
    elif args.command == "profile-check":
        cmd_profile_check(args)
    elif args.command == "doctor":
        cmd_doctor(args)
    elif args.command == "anchor":
        cmd_anchor(args)
    elif args.command in ("circuit-breaker", "circuit_breaker"):
        cmd_circuit_breaker(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
