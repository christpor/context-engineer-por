## Module 13 — Project Brain for Big/Multi-Agent Projects

For solo scripts, 3-layer (Router → AGENT.md → LAWS.md, Module 1) is enough. Past one package or
past one agent acting at a time, add this layer. Evidence: agents.md spec + Codex + Kiro all converge
on nested `AGENTS.md` as the cross-harness standard (research S1, S5, S7); Cognition's multi-agent
postmortem shows silent conflicting assumptions when agents don't share decisions (S9).

### 1. Nested AGENTS.md (the portable project brain)
```
repo-root/AGENTS.md          ← whole-project rules, stack, top-level commands
services/api/AGENTS.md       ← backend-specific: endpoints, DB access rules, auth
packages/ui/AGENTS.md        ← frontend-specific: component conventions, state pattern
```
- Nearest file to the edited code wins (S1). Root file stays short — package files hold detail.
- **Hard cap:** combined size of every `AGENTS.md`/`AGENT.md` root→leaf ≤ 32 KiB (S7 — Codex-class
  harnesses concatenate and silently truncate past this; `token_audit.py doctor` checks it).
- This is the file client teams inherit later — keep it harness-neutral (no "Kiro"/"Claude" specifics)
  and free of personal content (Module 11 boundary, enforced by `doctor`'s leak check).

### 2. DECISIONS.md — shared decision log (root of the project, one file)
Every agent reads this before acting; every agent appends before making a choice another agent's
work depends on. Fixes S9's failure mode: two agents built on conflicting unstated assumptions.
```markdown
## 2026-10-01 — API pagination uses cursor, not offset
Why: dataset grows unbounded, offset drifts under concurrent writes.
Binds: any endpoint returning a list. Do not add offset params without updating this entry.
```
Append-only. Keep entries short — this is a decision index, not a design doc.

### 3. PROGRESS.md / feature list (per active work session)
Anthropic's long-running-harness pattern (S8): a comprehensive feature list prevents an agent from
declaring victory after one feature, and a progress file prevents a fresh agent from re-doing (or
undoing) finished work.
```markdown
## Feature list (written once, checked off, never silently reduced)
- [ ] Booking form validates phone number server-side
- [x] Booking form renders — verified: `curl -s localhost:3000/api/book -d ...` returns 200

## Progress log (append each session)
2026-10-01: booking form done, verified end-to-end via curl. Next: SMS confirm.
```
"Done" requires the S8 lesson: verify end-to-end (curl/browser as a user would), not just "code compiles."

### 4. Isolation rule for concurrent agents
Research (S6 vs S9) disagrees on multi-agent value depending on task shape — resolved for coding here:
- **Default:** 1 lead agent, ≤2 short-lived read-only helper agents (matches WORKFLOW.md's cap).
- **Parallel writers allowed only if:** they touch disjoint files/services AND the contract between
  them (API shape, DB schema) is frozen and written in DECISIONS.md BEFORE either starts.
- **Never:** two agents editing the same file, or one agent's output silently assumed by another
  without a DECISIONS.md entry.

### Output Contract
When a project crosses into Tier 2/3 (Module 1) or gets a second concurrent agent:
1. `AGENTS.md` at root + one per package that needs its own rules.
2. `DECISIONS.md` at root, started empty, first entry = the stack/architecture choice that got you here.
3. `PROGRESS.md` per active feature/sprint (not one giant file for the whole project lifetime).
4. Run `token_audit.py doctor <root>` — must exit 0 before calling the project brain "set up."
