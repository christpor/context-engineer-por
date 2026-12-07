# CHANGELOG — context-engineer-por

**v8.0 — 2026-11-18.** Shipped Active State Anchor (`token_audit.py anchor`) and Token & Loop Circuit Breaker (`token_audit.py circuit-breaker`). Solves agent amnesia across git branches and worktrees by emitting a sub-50-token live state header (branch, commit hash, dirty count, active TODO task). Halts runaway agent loops via Dual Failure Triggers: 3 consecutive task verify failures (3-Strike Rule) and 5 file edits without green verify (Thrash Rule), protecting ThinkPad X280 RAM and API rate limits. Added Module 14 (`modules/14-state-anchor.md`), full test suite (`scripts/anchor_and_circuit.test.ts`), and eval specification (`evals/evals.json`).

**v7.0 — 2026-10-01.** Doctor-driven audit: `token_audit.py doctor` (vault-path drift, 32KiB
combined-AGENTS.md cap per Codex docs, unlinked-module scan, personal-brain-leak scan into
client repos) replaces judgment-only Phase 0 checks. Fixed real drift `doctor` found: Module 12
claimed vault at `~/.agents/memory/`, brain-log actually writes to
`/home/christ/christpor_agent_skills/.agents/memory` (VAULT_DIR is now the stated source of
truth). Linked 4 orphaned files (`06-skill-index.md`, `10-universal.md`,
`02-session-playbook.md`, `evidence.md`) into the router table. Added Module 13
(Project Brain: nested AGENTS.md, DECISIONS.md, PROGRESS.md, multi-agent handoff contract,
concurrency cap) for big/multi-package/multi-agent projects — research-backed (agents.md spec,
Codex/Kiro docs, Anthropic multi-agent + long-running-harness posts, Cognition's
don't-build-multi-agents critique; ledger in `.scratchpad/research.md`). Replaced Phase 0's
"Tri-Node Swarm (3 subagents)" / "mathematically prove" language (unenforceable, conflicted
with `~/.agent-profile/WORKFLOW.md`'s ≤2-helper cap) with the concurrency cap + doctor checks.
Added Kiro/Codex rows to Universal Vocabulary table. Moved this changelog and the Cognitive
Identity Layer section out of SKILL.md to cut its size.

**v6.2 — 2026-09-22.** Added Module 12 (Epistemic Clone Vault & Universal Telemetry). Enforced
4-Tier Memory Topology (Tier 0 ≤100-line sprint, Tier 1 TIMELINE.md master table, Tier 2 atomic
daily logs, Tier 3 JSONL clone vectors). Integrated `brain-log` cross-project CLI protocol for
zero-working-tree-pollution handoffs across disparate repositories.

**v6.1 — 2026-08-24.** Added Module 11 (Skill Integrity Checklist) — mandatory sections for
infra/billing/auth/data-touching skills. Hardened Module 08 with proactive scan (check learnings
+ skill completeness BEFORE executing, not just after mistakes). Extended Reference 01 audit
protocol with 5-point Infra Safety Audit + 3 new red flags. Triggered by billing incident where
`kapi-deployment` skill had no cost section → $5/month burned on idle container.

**v6.0 — 2026-07-02.** Model-agnostic refactor. All model names/IDs/windows/prices now live in
ONE file — `references/00-model-profiles.md` (new model = add one row, zero module edits).
`references/03-model-routing.md` rewritten as tier routing; `modules/04-model-tier.md` deduped
into a router; burn-rate + cache-TTL discipline added to `modules/03-session.md` (the Fable 5
fast-burn lesson). Fork drift resolved: the parallel copy under `skills-por-goal-june-2026/` is
now a stub pointing here.

**v5.4 — 2026-07-01.** Synced forward from a parallel copy of this skill that had drifted
(`skills-por-goal-june-2026/11_automation_builder/context-engineer-por/`) — this file was stale at
v5.0 while that copy reached v5.4. Real changes brought over: Hermes Agent (NousResearch) 4-phase
compression structure in `modules/03-session.md` (not the 50%/85% trigger numbers — no
token-counter instrument exists here to check them against); durable-state-check-before-retry +
successful-workflow capture in `modules/08-correction.md`; and `scripts/token_audit.py` — a real
stdlib instrument that scans for router/brain/skill files over budget and verifies
compression-summary ratios, replacing manual `wc -l`/`wc -w` guesses. First run on this repo
caught `.agents/AGENT.md` at 133/100 lines, since fixed. Both copies should be reconciled
properly rather than left as two live forks — flagged.

**v5.0 — 2026-06-30.** Integrated Subagent Swarm context isolation and Frontmatter loading
token rules.
