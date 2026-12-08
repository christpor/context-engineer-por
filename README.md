<p align="center">
  <img src="./assets/context_hero_banner.jpg" alt="Context Engineer Por" width="760" />
</p>

# context-engineer-por

Production context-engineering operating system and deterministic token-budget toolkit for coding agents. It keeps router files (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) compact, prevents agent amnesia across long sessions, and enforces hard pre-push security and context hygiene gates.

Context is a finite attention budget: past a threshold, extra instructions actively degrade reasoning—especially on smaller or faster models. `context-engineer-por` replaces bloated prompt walls with progressive-disclosure modules, a dependency-free `token_audit.py` doctor, an ultra-dense `<50`-token state anchor, and a pre-push `sovereign-gate` script.

Works across **Antigravity CLI (`agy`)**, **Claude Code**, **OpenAI Codex CLI**, **Kiro CLI**, **OpenCode**, **CommandCode**, **Cursor**, **GitHub Copilot**, and **Windsurf** via [SKILL.md](./SKILL.md).

## Installation

Requires `python3` (zero third-party Python dependencies). Optional: `bun` (for anchor/circuit tests) and `gitleaks` (for `sovereign-gate`).

<details>
<summary>Install via Git + Symlink Installer (30-second setup)</summary>

```bash
git clone https://github.com/christpor/context-engineer-por.git ~/projects/context-engineer-por
cd ~/projects/context-engineer-por
bash ./install.sh
```

`install.sh` symlinks `sovereign-gate` into `~/.local/bin/sovereign-gate` and symlinks this skill into every detected harness directory (`~/.gemini/config/skills`, `~/.claude/skills`, `~/.kiro/skills`, `~/.config/opencode/skills`, `~/.commandcode/skills`, `~/.codex/skills`, `~/.agents/skills`) without creating stale copies.

</details>

<details>
<summary>Install via ~/.agent-profile</summary>

Enable `context-engineer-por` in `~/.agent-profile/skills.txt` and run:

```bash
~/.agent-profile/sync-skills.sh --check
~/.agent-profile/sync-skills.sh
```

</details>

### Quick Run

```bash
# Audit any repository for router/brain line budgets, 32KiB caps, drift, and TODO integrity
python3 ./scripts/token_audit.py doctor /path/to/your-project

# Emit a <50-token live state anchor for fresh session startup
python3 ./scripts/token_audit.py anchor /path/to/your-project

# Install the pre-push security and context hygiene hook in any git repo
sovereign-gate --install-hook
```

## Why This Exists (Problem -> Fix)

### 1. Bloated instruction files degrade model accuracy -> Doctor-driven line & byte budgets
[scripts/token_audit.py](./scripts/token_audit.py) (`doctor` and `audit`) measures router files (<=50 lines), `AGENT.md` brains (<=100 lines), combined `AGENTS.md` byte totals against the 32KiB cap, unlinked modules, and `TODO.md` verification integrity—replacing model vibes with deterministic exit codes.

### 2. Long sessions cause agent amnesia and runaway edit loops -> `<50`-token State Anchor & Circuit Breaker
[modules/14-state-anchor.md](./modules/14-state-anchor.md) and `token_audit.py anchor` / `circuit-breaker` pin active branch and task state in under 50 tokens while halting runaway loops after 3 consecutive task failures or 5 file edits without a green verify.

### 3. Loading every rule at once burns context window -> Progressive 3-Tier Module Router
[SKILL.md](./SKILL.md) acts as a compact router (~1,086 tokens) that loads only the single module needed on demand—from Tier 1 small scripts to Tier 3 multi-package projects ([modules/13-project-brain.md](./modules/13-project-brain.md)).

### 4. Secrets or oversized context slip into public commits -> Sovereign Pre-Push Gate
[scripts/sovereign_gate.sh](./scripts/sovereign_gate.sh) runs a 5-stage pre-push check (Gitleaks credential scan, token heuristics, dependency audit, context budget check, and private vault protection) before code leaves your machine.

## Reference

### Scripts & Core Files

| File | Purpose |
|---|---|
| [SKILL.md](./SKILL.md) | Core router, Universal Vocabulary table, Phase 0 doctor rules, and 3-Tier Output Contract |
| [install.sh](./install.sh) | Symlink-safe installer for `sovereign-gate` and all 7 harness skill directories |
| [scripts/token_audit.py](./scripts/token_audit.py) | CLI for `audit`, `doctor`, `summary-check`, `profile-check`, `anchor`, and `circuit-breaker` |
| [scripts/sovereign_gate.sh](./scripts/sovereign_gate.sh) | 5-stage pre-push security and context hygiene gate (`--install-hook`) |
| [scripts/test_token_audit.py](./scripts/test_token_audit.py) | 16 Python unit tests for `token_audit.py` |
| [scripts/anchor_and_circuit.test.ts](./scripts/anchor_and_circuit.test.ts) | 4 Bun integration tests for state anchor and circuit breaker |
| [CHANGELOG.md](./CHANGELOG.md) | Version history (current: v7.1) |

<details>
<summary>Modules & References (20 files)</summary>

**Modules**
- [modules/00-architecture.md](./modules/00-architecture.md) — 3-Layer context architecture
- [modules/01-design.md](./modules/01-design.md) — Tier 1–3 progressive context setup
- [modules/02-trim.md](./modules/02-trim.md) — Trimming bloated context files
- [modules/03-session.md](./modules/03-session.md) — Session compaction and token diet
- [modules/04-model-tier.md](./modules/04-model-tier.md) — Choosing model tiers by task complexity
- [modules/05-amnesia.md](./modules/05-amnesia.md) — Diagnosing and fixing agent amnesia
- [modules/06-skill-index.md](./modules/06-skill-index.md) — Building and pruning `SKILL_INDEX.md`
- [modules/07-handoff.md](./modules/07-handoff.md) — Structured session handoff protocol
- [modules/08-correction.md](./modules/08-correction.md) — Turning repeated mistakes into rules/skills
- [modules/09-cross-tool.md](./modules/09-cross-tool.md) — Switching coding-agent harnesses mid-project
- [modules/10-universal.md](./modules/10-universal.md) — Just-in-time retrieval and verify-before-done
- [modules/11-skill-integrity.md](./modules/11-skill-integrity.md) — Safety checks for infra/auth/billing skills
- [modules/12-epistemic-clone-vault.md](./modules/12-epistemic-clone-vault.md) — Long-term memory vault integration
- [modules/13-project-brain.md](./modules/13-project-brain.md) — Nested `AGENTS.md` and `DECISIONS.md` for monorepos
- [modules/14-state-anchor.md](./modules/14-state-anchor.md) — Active state anchor and loop circuit breaker

**References**
- [references/00-model-profiles.md](./references/00-model-profiles.md) — Model context windows and burn rates
- [references/01-audit-protocol.md](./references/01-audit-protocol.md) — Full existing-project context audit
- [references/02-session-playbook.md](./references/02-session-playbook.md) — End-to-end worked session playbook
- [references/03-model-routing.md](./references/03-model-routing.md) — Cost-aware model routing table
- [references/evidence.md](./references/evidence.md) — Source citations behind context-budget rules

</details>

## Verification

Run the full local test suite (must exit 0):

```bash
python3 -m unittest ./scripts/test_token_audit.py
bun test ./scripts/anchor_and_circuit.test.ts
python3 ./scripts/token_audit.py doctor .
```

## License

[MIT](./LICENSE)
