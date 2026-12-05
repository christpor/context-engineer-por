<p align="center">
  <img src="assets/context_hero_banner.jpg" alt="Context Engineer Por" width="760" />
</p>

# Context Engineer Por

Context engineering and session handoff skills that I use every day to keep AI coding agents fast, focused, and cheap — even on an 8GB laptop.

Large context windows (200k–2M tokens) are deceptive. Once a conversation fills with stale diffs, tool logs, and unpruned docs, models lose attention, forget rules, and burn credits re-reading noise.

`context-engineer-por` fixes this with strict token budgets, progressive module loading, clean session handoffs, and automated pre-push checks. It works with Claude Code, Codex, Cursor, Windsurf, Kiro, OpenCode, and Antigravity CLI.

## Installation (30-second setup)

Pick one method below.

### 1. Get the skill

<details>
<summary><strong>Any agent via skills.sh</strong></summary>

```bash
npx skills add christpor/context-engineer-por
```

</details>

<details>
<summary><strong>Global installer (macOS / Linux)</strong></summary>

Clones the repo, symlinks `sovereign-gate` into `~/.local/bin`, and syncs the skill into every detected agent directory (`.claude`, `.gemini`, `.kiro`, `.opencode`, `.commandcode`):

```bash
git clone https://github.com/christpor/context-engineer-por.git
cd context-engineer-por
chmod +x install.sh && ./install.sh
```

</details>

<details>
<summary><strong>Manual install (Claude Code, Codex, Cursor, Gemini CLI)</strong></summary>

Copy `SKILL.md`, `modules/`, `references/`, and `scripts/` into your agent's skill folder:

```bash
# Example for Claude Code
mkdir -p ~/.claude/skills/context-engineer-por
cp -r SKILL.md modules references scripts ~/.claude/skills/context-engineer-por/
```

</details>

### 2. Run it in your repo

Invoke `/context-engineer-por` at the start of a project to scaffold your memory files, or at the end of a session to compact state and hand off cleanly to the next chat.

## Why This Skill Exists

I built this skill to fix four failure modes I kept hitting while shipping software with coding agents.

### #1: The Agent Forgets Everything Between Sessions

> "Context is a finite attention budget. Every token competes with every other token."

**The Problem**: You finish a productive session, open a new chat the next morning, and spend 15 minutes re-explaining your architecture, rules, and what broke yesterday.

**The Fix**: Split project memory into two strict files instead of one giant `AGENTS.md`:

- **`context/AGENT.md`** (<= 100 lines) — Stable architecture invariants, stack, and hard rules.
- **`context/STATE.md`** (<= 50 lines) — Current sprint goal, active blockers, and the next 3 tasks.

Detailed specs live in `docs/` and load only when needed. Any agent boots in under two seconds with zero amnesia. See [`modules/00-architecture.md`](./modules/00-architecture.md) and [`modules/07-handoff.md`](./modules/07-handoff.md).

### #2: Long Sessions Burn Credits and Degrade Reasoning

**The Problem**: Dumping entire 500-line skill docs, logs, and old conversations into context slows down responses, spikes token bills, and causes silent hallucinations.

**The Fix**:

- **Progressive retrieval**: Read only YAML frontmatter first; load a specific module only when triggered.
- **Byte-stable caching**: Keep static instructions at the top of system/router files and push dynamic state to the bottom.
- **Automated budget checks**: Run [`scripts/token_audit.py`](./scripts/token_audit.py) to measure line counts and token budgets before context bloats.

```bash
python3 scripts/token_audit.py .
```

See [`modules/02-trim.md`](./modules/02-trim.md) and [`modules/03-session.md`](./modules/03-session.md).

### #3: Every Agent Reads Different Config Files

**The Problem**: Switching between Claude Code, Codex, Cursor, Windsurf, and Antigravity usually means duplicating and drifting instructions across five files.

**The Fix**: Keep one shared `context/AGENT.md` + `context/STATE.md` core, and keep each tool's root router file under 50 lines pointing to it:

| Concept | Claude Code | Cursor | Codex / Antigravity | Windsurf | Copilot |
|---|---|---|---|---|---|
| **Router file** | `CLAUDE.md` | `.cursorrules` | `AGENTS.md` | `.windsurfrules` | `.github/copilot-instructions.md` |
| **Agent brain** | `context/AGENT.md` | `context/AGENT.md` | `context/AGENT.md` | `context/AGENT.md` | `context/AGENT.md` |
| **Working state** | `context/STATE.md` | `context/STATE.md` | `context/STATE.md` | `context/STATE.md` | `context/STATE.md` |

See [`modules/09-cross-tool.md`](./modules/09-cross-tool.md) and [`modules/10-universal.md`](./modules/10-universal.md).

### #4: Agents Leak Secrets or Ship Bloated Context

**The Problem**: Fast agent loops can accidentally stage `.env` tokens, bloated router files, or unvetted changes.

**The Fix**: Run [`scripts/sovereign_gate.sh`](./scripts/sovereign_gate.sh) (`sovereign-gate` after running `./install.sh`) before pushing to audit secrets, token heuristics, context line budgets, and untracked files.

## Reference

### Core

- **[`SKILL.md`](./SKILL.md)**: Main router, Phase 0 audit rules, and Tier 1–3 progressive setup contract.
- **[`scripts/token_audit.py`](./scripts/token_audit.py)**: Dependency-free token and line-budget auditor.
- **[`scripts/sovereign_gate.sh`](./scripts/sovereign_gate.sh)**: Pre-push security and context budget gate.

### Modules

- **[`00-architecture.md`](./modules/00-architecture.md)**: 3-layer context architecture and attention budget rules.
- **[`01-design.md`](./modules/01-design.md)**: Setting up Tier 1–3 context files (`USER.md`, `SOUL.md`, `IDENTITY.md`).
- **[`02-trim.md`](./modules/02-trim.md)**: Aggressive token trimming and pruning bloated docs.
- **[`03-session.md`](./modules/03-session.md)**: Session lifecycle, checkpointing, and compaction protocols.
- **[`04-model-tier.md`](./modules/04-model-tier.md)**: Routing tasks by complexity, latency, and cost.
- **[`05-amnesia.md`](./modules/05-amnesia.md)**: Fixing agent amnesia when a fresh session loses context.
- **[`06-skill-index.md`](./modules/06-skill-index.md)**: Building and trimming a `SKILL_INDEX.md` router.
- **[`07-handoff.md`](./modules/07-handoff.md)**: Structured handoffs between sessions and subagents.
- **[`08-correction.md`](./modules/08-correction.md)**: Capturing repeated mistakes and turning workflows into skills.
- **[`09-cross-tool.md`](./modules/09-cross-tool.md)**: Switching AI tools mid-project without losing state.
- **[`10-universal.md`](./modules/10-universal.md)**: Universal context conventions and verify-before-done discipline.
- **[`11-skill-integrity.md`](./modules/11-skill-integrity.md)**: Safety checks for skills touching infra, auth, billing, or data.
- **[`12-epistemic-clone-vault.md`](./modules/12-epistemic-clone-vault.md)**: Cross-project `brain-log` memory vault architecture.

### References

- **[`00-model-profiles.md`](./references/00-model-profiles.md)**: Context limits and attention thresholds across models.
- **[`01-audit-protocol.md`](./references/01-audit-protocol.md)**: Full audit protocol for existing repositories.
- **[`02-session-playbook.md`](./references/02-session-playbook.md)**: End-to-end worked session example from start to handoff.
- **[`03-model-routing.md`](./references/03-model-routing.md)**: Concrete planner/worker model routing rules.
- **[`evidence.md`](./references/evidence.md)**: Source evidence behind the context engineering rules.

## License

[MIT](./LICENSE) — Christpor Rin
