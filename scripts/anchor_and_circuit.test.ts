import { describe, it, expect, beforeEach, afterEach } from "bun:test";
import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";

const SCRIPT_PATH = join(import.meta.dir, "token_audit.py");

describe("Anchor and Circuit Breaker Suite", () => {
  let tmp: string;

  beforeEach(() => {
    tmp = mkdtempSync(join(tmpdir(), "anchor_test_"));
    // Initialize minimal git repo in tmp
    spawnSync("git", ["init", "-b", "main"], { cwd: tmp });
    spawnSync("git", ["config", "user.email", "test@test.local"], { cwd: tmp });
    spawnSync("git", ["config", "user.name", "Tester"], { cwd: tmp });
  });

  afterEach(() => {
    rmSync(tmp, { recursive: true, force: true });
  });

  it("anchor outputs structured YAML under 50 tokens with branch and active task", () => {
    writeFileSync(join(tmp, "hello.txt"), "hello world");
    spawnSync("git", ["add", "hello.txt"], { cwd: tmp });
    spawnSync("git", ["commit", "-m", "init commit"], { cwd: tmp });

    // Create a TODO.md with an in-progress task
    writeFileSync(
      join(tmp, "TODO.md"),
      `# TODO\n- [~] T1: Build camera bridge | file: cam.ts | verify: bun test cam.test.ts\n`
    );

    const res = spawnSync("python3", [SCRIPT_PATH, "anchor", tmp], { encoding: "utf8" });
    expect(res.status).toBe(0);
    const stdout = res.stdout;

    expect(stdout).toContain("anchor:");
    expect(stdout).toContain("branch: main");
    expect(stdout).toContain("T1: Build camera bridge");
    expect(stdout).toContain("verify: bun test cam.test.ts");

    // Token count heuristic (~4 chars/token)
    const tokenEst = Math.ceil(stdout.length / 4);
    expect(tokenEst).toBeLessThan(50);
  });

  it("circuit-breaker resets and tracks safe state", () => {
    const res = spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--reset"], { encoding: "utf8" });
    expect(res.status).toBe(0);
    expect(res.stdout).toContain("circuit_breaker: OK (consecutive failures: 0/3, max file edits: 0/5)");
  });

  it("circuit-breaker halts on 3 consecutive task failures", () => {
    spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--reset"]);
    
    // Fail 1
    let res = spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--record-fail", "T1"], { encoding: "utf8" });
    expect(res.status).toBe(0);
    expect(res.stdout).toContain("1/3");

    // Fail 2
    res = spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--record-fail", "T1"], { encoding: "utf8" });
    expect(res.status).toBe(0);
    expect(res.stdout).toContain("2/3");

    // Fail 3 -> Triggers hard stop
    res = spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--record-fail", "T1"], { encoding: "utf8" });
    expect(res.status).toBe(1);
    expect(res.stdout).toContain("[CIRCUIT BREAKER TRIGGERED]");
    expect(res.stdout).toContain("Task T1 failed 3 consecutive times");

    // Recovery: record pass clears failure count
    res = spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--record-pass", "T1"], { encoding: "utf8" });
    expect(res.status).toBe(0);
    expect(res.stdout).toContain("0/3");
  });

  it("circuit-breaker halts on 5 consecutive file edits without green verify", () => {
    spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--reset"]);

    for (let i = 1; i <= 4; i++) {
      const res = spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--record-edit", "src/auth.ts"], { encoding: "utf8" });
      expect(res.status).toBe(0);
      expect(res.stdout).toContain(`${i}/5`);
    }

    // 5th edit triggers circuit breaker halt
    let res = spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--record-edit", "src/auth.ts"], { encoding: "utf8" });
    expect(res.status).toBe(1);
    expect(res.stdout).toContain("[CIRCUIT BREAKER TRIGGERED]");
    expect(res.stdout).toContain("File src/auth.ts edited 5 times without passing verify");

    // Verification resets file edit thrashing counter
    res = spawnSync("python3", [SCRIPT_PATH, "circuit-breaker", tmp, "--record-verified"], { encoding: "utf8" });
    expect(res.status).toBe(0);
    expect(res.stdout).toContain("max file edits: 0/5");
  });
});
