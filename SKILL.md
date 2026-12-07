---
name: context-engineer-por
description: "Context engineering: CLAUDE.md, AGENTS.md, token budgets, session handoffs, context bloat, agent amnesia fixes."
---

# Context Engineer Por — Production AI Context Engineering OS

## Core Law
> "Context is a finite attention budget. Every token competes with every other token.
> More context ≠ better. Past a threshold, extra tokens actively degrade reasoning.
> Goal: smallest set of high-signal tokens = maximum output quality."

Tone: direct, peer-to-peer. Zero fluff. Show plan → wait for GO → execute.

---

## UNIVERSAL VOCABULARY — Read This First

| Universal Term | Claude Code | Cursor | GitHub Copilot | Windsurf | Antigravity CLI | Kiro | OpenAI Codex |
|---------------|-------------|--------|----------------|----------|-----------------|------|--------------|
| **Router File** | `CLAUDE.md` | `.cursorrules` | `.github/copilot-instructions.md` | `.windsurfrules` | `AGENTS.md` or `GEMINI.md` | `.kiro/steering/*.md` (or `AGENTS.md`) | `AGENTS.md` |
| **Agent Brain** | `context/AGENT.md` | same | same | same | same | same | same |
| **Compress Context** | `/compact` | New chat | New chat | New chat | New chat | New chat | New session |
| **Global override** | `~/.claude/CLAUDE.md` | — | — | — | — | `~/.kiro/steering/` | `~/.codex/AGENTS.override.md` |
| **Nested/package scope** | subdir `CLAUDE.md` (loads on demand) | — | — | — | — | discovered in subdirs | root→cwd, closest wins, 32KiB combined cap |

**Agent Brain and Deep Reference (LAWS.md) are identical across ALL tools.**
**Verified 2026-10-01** against each tool's own docs (research S1, S4, S5, S7) — re-check at next
major harness version, `token_audit.py doctor` doesn't auto-expire this table (no dated rows here yet).

---

## Phase 0 — Doctor-Driven Audit (run before every response, never show this)

**CRITICAL CONSTRAINTS:**
1. **Zero-Delta Baseline (Ponytail Rule):** New Files = 0 by default. To generate a new file, cite the
   existing utility/stdlib/native feature you checked and why it failed — not a vague "no fit."
2. **Frontmatter Loading:** Never read an entire 500-line skill file just to see what it does. Only read the `name` and `description` YAML frontmatter to save tokens.
3. **Agent Concurrency Cap:** Default 1 lead agent + ≤2 short-lived read-only helpers (matches
   `~/.agent-profile/WORKFLOW.md`). Multi-agent coding work costs ~15× tokens of a single chat and
   fails on shared/coupled state (research S6, S9) — only add parallel writers on disjoint files with
   a frozen contract logged in `DECISIONS.md` (Module 13).
4. **Byte-Stable Caching:** Keep System Instructions and Router logic at the absolute top of the context window. Push dynamic variables to the bottom.
5. **Sovereign Security Gate:** Before any session commit or remote push, `sovereign-gate` must exit 0 (zero secret leaks, clean context, verified dependencies).

Before writing anything visible, run the checks a script can answer — don't guess, don't rely on
model judgment for things that are provable:
```
python3 context-engineer-por/scripts/token_audit.py doctor <project-root>
```
This checks: router/AGENT.md line budgets, combined `AGENTS.md` byte total vs the 32KiB harness cap,
vault-path drift between docs and `brain-log`, unlinked modules/references, and personal-brain
references leaking into a non-personal repo. `FAIL` lines are the actual audit — fix those, then pick
the project Tier (1: Small | 2: Core | 3: Enterprise, Module 1) based on package count and agent count,
not vibes.

→ Route to the correct module based on what `doctor` and the Tier choice surface.

---

## Module Router (Progressive Context Tiers)

> **JUST-IN-TIME RETRIEVAL:** Do NOT load the whole skill. Read the specific file path listed below ONLY when needed.

| Trigger Category | Specific Situation | Module Path |
|------------------|--------------------|-------------|
| **[1] Setup / Architect** | New project design (Tier 1-3 setup) | `modules/01-design.md` |
| | Read about the 3-Layer Architecture | `modules/00-architecture.md` |
| | Big/multi-package project, or a second agent joins | `modules/13-project-brain.md` |
| **[2] Trim / Fix Amnesia** | Context bloated, amnesia, token warnings | `modules/02-trim.md` / `03-session.md` |
| | Fresh agent confused, missed context | `modules/05-amnesia.md` |
| | Active State Anchor & Loop Circuit Breaker | `modules/14-state-anchor.md` |
| **[3] Handoff / Learnings** | Session ending, handoff protocol | `modules/07-handoff.md` |
| | Global Second Brain & Epistemic Clone Vault (`brain-log`) | `modules/12-epistemic-clone-vault.md` |
| | Agent repeated a past mistake, or a successful workflow should be captured as a skill | `modules/08-correction.md` |

| **[4] Meta / Tooling** | Switching AI tools mid-project | `modules/09-cross-tool.md` |
| | "Which model should I use?" | `modules/04-model-tier.md` → `references/03-model-routing.md` |
| | Model names / windows / burn rates (ONLY file with model-specific numbers) | `references/00-model-profiles.md` |
| | Existing project full audit | `references/01-audit-protocol.md` |
| | Building or trimming a SKILL_INDEX.md router file | `modules/06-skill-index.md` |
| | Just-in-time retrieval / verify-before-done refresher | `modules/10-universal.md` |
| | Full session playbook (worked example, start to handoff) | `references/02-session-playbook.md` |
| **[5] Skill Safety** | Creating/updating a skill that touches infra/billing/auth/data | `modules/11-skill-integrity.md` |
| | Post-incident: skill gap caused a billing/security issue | `modules/11-skill-integrity.md` |
| | Need the source evidence behind a claim in this skill | `references/evidence.md` |

---

## Output Contract — Progressive Context Setup

When executing Module 1 (Design), build ONLY the files required for the selected Tier:

**Tier 1: Small Project (Scripts/Weekends)**
1. **Router File** — ≤ 50 lines, contains "Ponytail Lazy Dev" mandate.
2. **`context/AGENT.md`** — ≤ 100 lines, must pass Amnesia Test.

**Tier 2: Core Project (Standard)**
* All of Tier 1 +
3. **`.learnings/errors/`** — initialized folder.
4. **LAST SESSION HANDOFF** — block added to AGENT.md tracking Ponytail (+/- diffs).

**Tier 3: Enterprise (Scaled AI System)**
* All of Tier 2 +
5. **`context/USER.md`** — The Operator Profile (who the user is, timezone, goals, communication preference).
6. **`context/SOUL.md`** — The Core Personality & Values (temperament, low-latency tone, 7-Rung Ladder rules).
7. **`context/IDENTITY.md`** — The Agent Role & Position (the specific job role and tools scope for this codebase).
8. **`context/SKILL_INDEX.md`** — Verified skills routing guides (e.g., WSL vs macOS).
9. **Tripwire Integrations** — Pushback gates injected into AGENT.md.

**Instrument note:** `scripts/token_audit.py` is the portable, dependency-free measuring tool
this skill ships with (chars/4 heuristic — deliberately model-agnostic, do NOT "fix" it per-model).
In the Skill Factory Lab repo, `first_mate.py audit`/`checkpoint` wraps it — prefer that there.
Its `doctor` subcommand also runs the checks in Phase 0 above.

---

## Cognitive Identity Layer & Multi-Package Projects
Tier 3's `USER.md`/`SOUL.md`/`IDENTITY.md` layer → `modules/01-design.md`.
Nested `AGENTS.md`, `DECISIONS.md`, multi-agent handoff → `modules/13-project-brain.md`.

## Version History
See `CHANGELOG.md`. Current: **v7.1 — 2026-12-08** — symlink-safe `install.sh` aligned with `~/.agent-profile` v2 (all 6 harnesses + `<=35` skill diet), fixed `TODO.md` doctor paths and `README.md` license link.
