## Module 7 — Session Handoff Protocol

Write this to `context/AGENT.md` at the end of EVERY session — before closing.

```
## LAST SESSION HANDOFF ([date])
**Built:**
- [feature/fix] — [commit hash if local, ✅ if pushed]

**Next session:** [exact first task + skill to load]
```

**Rule:** CURRENT STATE stale by 2+ sessions → update it now.
Handoff block + current state = 30-second brief for the next agent.

### How to write the summary (Anthropic's compaction recipe)
A handoff IS a compaction — you're distilling a long session into a few high-signal lines. Do it in
this order, because getting it wrong silently loses work:
1. **Maximize recall first** — capture *every* thing that matters before trimming for style. A pretty
   summary that drops the one unresolved bug is worse than an ugly complete one.
2. **Then tighten for precision** — cut redundancy once nothing important is missing.
3. **Always preserve:** architecture decisions, **unresolved bugs**, and *why* you chose an approach
   (the **reasoning trace**, not just the conclusion — the next agent needs to backtrack if it was wrong).
4. **Always discard:** redundant tool outputs, raw logs, exploratory dead-ends. Those are noise next session.
5. **Universal Epistemic Sync (`brain-log`):** After updating local `AGENT.md`, invoke `brain-log` (see `modules/12-epistemic-clone-vault.md`) to broadcast the session's TL;DR, decisions, and takeaways into the global second brain (`VAULT_DIR` — see Module 12) with zero git pollution.

### Multi-Agent Handoff Contract (when more than one agent touches the project)
A "Built:" list is enough for solo work. Once a second agent (or a fresh session that might act
concurrently with another) touches the same repo, the handoff must also state, per
research finding S9 (actions carry implicit decisions — silence causes conflicting assumptions):
1. **In-progress state** — exactly what is half-done right now (e.g. "migration written, not applied").
2. **Invariants that must hold** — facts the next agent must NOT break (e.g. "API response shape frozen until v2").
3. **Do-not-touch list** — files/areas another agent owns this cycle.
4. **Verify command** — the one command that proves the handoff's claimed state is real.
See `modules/13-project-brain.md` for the full nested-project version (`DECISIONS.md`, `PROGRESS.md`).

