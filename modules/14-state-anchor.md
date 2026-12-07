## Module 14 — Active State Anchor & Token Circuit Breaker

Eliminates the two most common catastrophic failures in autonomous agent engineering:
1. **Agent Amnesia & Worktree Desync:** The agent begins work without ground-truth context of the current git branch, pending migrations, or active task, causing hallucinated code or corrupted worktrees.
2. **Runaway Loop Quota Burn:** The agent hits an error and loops repeatedly across turns, burning hundreds of thousands of tokens and crashing CLI rate limits before the user notices.

---

### 1. Active State Anchor (`token_audit.py anchor`)

Run on session startup or after context switches to anchor the model to ground reality in under 50 tokens:

```bash
python3 context-engineer-por/scripts/token_audit.py anchor <project-root>
```

**Output Contract (<50 tokens):**
```yaml
---
anchor:
  branch: develop (7a8b9c0)
  dirty_files: 3
  task: T1: Build camera bridge | file: cam.ts | verify: bun test cam.test.ts
---
```

**Why it works:**
- Eliminates multi-thousand token raw `git status` / `git log` dumps.
- Anchors the agent directly to the active `- [~] Tn` or first open `- [ ] Tn` task.
- Prevents worktree cross-talk when jumping between parallel clones.

---

### 2. Token & Loop Circuit Breaker (`token_audit.py circuit-breaker`)

Enforces deterministic hard stops against runaway agent loops. Tracks session attempts locally in `.scratchpad/circuit_breaker.json`.

```bash
# Check current circuit status
python3 context-engineer-por/scripts/token_audit.py circuit-breaker <project-root>

# Record task verify outcome
python3 context-engineer-por/scripts/token_audit.py circuit-breaker <project-root> --record-fail T1
python3 context-engineer-por/scripts/token_audit.py circuit-breaker <project-root> --record-pass T1

# Record file edit / reset on green verify
python3 context-engineer-por/scripts/token_audit.py circuit-breaker <project-root> --record-edit src/auth.ts
python3 context-engineer-por/scripts/token_audit.py circuit-breaker <project-root> --record-verified
```

#### Dual Failure Triggers:
1. **3 Consecutive Task Fails (3-Strike Rule):** If a task verify command fails 3 times in a row, the tool exits with code 1:
   ```text
   [CIRCUIT BREAKER TRIGGERED]
   - Task T1 failed 3 consecutive times (limit 3). STOP looping. Research the blocker or ask user.
   ```
2. **5 File Edits Without Verify (Thrash Rule):** If the same file is modified 5 times without passing a verify check, the tool exits with code 1:
   ```text
   [CIRCUIT BREAKER TRIGGERED]
   - File src/auth.ts edited 5 times without passing verify (limit 5). STOP thrashing. Run verify or re-read requirements.
   ```

**Recovery:**
- For tasks: run research, fix root cause, or mark `[!]` in `TODO.md` with explicit reason. Once passed, `--record-pass <task_id>` clears the fail counter.
- For files: running a passing verification check and calling `--record-verified` resets all file edit counters.
