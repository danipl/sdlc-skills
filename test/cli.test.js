import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CLI = path.join(ROOT, "cli", "sdlc-skills.js");
const SKILLS = fs.readdirSync(path.join(ROOT, "skills")).filter((s) =>
  fs.existsSync(path.join(ROOT, "skills", s, "SKILL.md")),
);

function sandbox() {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "sdlc-skills-home-"));
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), "sdlc-skills-proj-"));
  const env = { ...process.env, HOME: home, USERPROFILE: home };
  delete env.CLAUDE_CONFIG_DIR;
  delete env.CODEX_HOME;
  delete env.XDG_CONFIG_HOME;
  const run = (...args) => spawnSync(process.execPath, [CLI, ...args], { cwd, env, encoding: "utf8" });
  return { home, cwd, run };
}

const manifest = (dir) => JSON.parse(fs.readFileSync(path.join(dir, ".sdlc-skills.json"), "utf8"));

test("version matches package.json", () => {
  const pkg = JSON.parse(fs.readFileSync(path.join(ROOT, "package.json"), "utf8"));
  assert.equal(execFileSync(process.execPath, [CLI, "--version"], { encoding: "utf8" }).trim(), pkg.version);
});

test("global install for all agents writes each shared folder once", () => {
  const { home, run } = sandbox();
  const r = run("install", "--agent", "all", "--global");
  assert.equal(r.status, 0, r.stderr);
  for (const dir of [".claude/skills", ".gemini/config/skills", ".agents/skills"]) {
    const full = path.join(home, dir);
    for (const s of SKILLS) assert.ok(fs.existsSync(path.join(full, s, "SKILL.md")), `${dir}/${s}`);
    assert.deepEqual(manifest(full).skills, [...SKILLS].sort());
  }
  // shared ~/.agents/skills appears once, listing all the agents that read it
  assert.equal(r.stdout.match(/\.agents\/skills/g).length, 1);
  assert.match(r.stdout, /Codex, OpenCode, Pi, Qwen Code, Kilo Code/);
});

test("install goes into the project by default and says so", () => {
  const { home, cwd, run } = sandbox();
  const r = run("install", "--agent", "claude");
  assert.equal(r.status, 0, r.stderr);
  assert.ok(fs.existsSync(path.join(cwd, ".claude/skills/sdlc-config/SKILL.md")));
  assert.ok(!fs.existsSync(path.join(home, ".claude")));
  assert.match(r.stderr, /installing into this project only/);
  assert.match(r.stderr, /--global/);
  // update, list and uninstall act on the project by default too
  assert.equal(run("update").status, 0);
  assert.match(run("list").stdout, /^claude\s+\S+\s+\d+\.\d+\.\d+/m);
  assert.equal(run("uninstall").status, 0);
  assert.ok(!fs.existsSync(path.join(cwd, ".claude/skills/sdlc-config")));
});

test("no scope note when the scope is chosen", () => {
  for (const flag of ["--global", "--project"]) {
    const { run } = sandbox();
    const r = run("install", "--agent", "claude", flag);
    assert.equal(r.status, 0, r.stderr);
    assert.doesNotMatch(r.stderr, /installing into this project only/, flag);
  }
});

test("update without --global does not touch a global install", () => {
  const { run } = sandbox();
  run("install", "--agent", "claude", "--global");
  const r = run("update");
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /not installed in this project/);
  assert.match(run("update", "--global", "--dry-run").stdout, /would install/);
});

test("project install uses project folders", () => {
  const { cwd, run } = sandbox();
  const r = run("install", "--agent", "claude,codex", "--project");
  assert.equal(r.status, 0, r.stderr);
  assert.ok(fs.existsSync(path.join(cwd, ".claude/skills/sdlc-config/SKILL.md")));
  assert.ok(fs.existsSync(path.join(cwd, ".agents/skills/sdlc-config/SKILL.md")));
});

test("auto-detects installed agents and fails when none is found", () => {
  const { home, run } = sandbox();
  assert.notEqual(run("install", "--global").status, 0);
  fs.writeFileSync(path.join(home, ".claude.json"), "{}");
  const r = run("install", "--global");
  assert.equal(r.status, 0, r.stderr);
  assert.ok(fs.existsSync(path.join(home, ".claude/skills/sdlc-config")));
  assert.ok(!fs.existsSync(path.join(home, ".agents/skills")));
});

test("an install does not make later runs detect agents that are not there", () => {
  const { home, run } = sandbox();
  run("install", "--agent", "all", "--global");
  const r = run("install", "--global");
  assert.notEqual(r.status, 0, "no agent config exists, so nothing should be detected");
  assert.match(run("list").stdout, /^claude\s+no\b/m);
});

test("a shared folder names every agent that reads it", () => {
  const { run } = sandbox();
  run("install", "--agent", "codex");
  const r = run("uninstall", "--agent", "codex");
  assert.match(r.stdout, /Codex, OpenCode, Pi, Qwen Code, Kilo Code/);
});

test("a re-run finishes an install that stopped halfway", () => {
  const { home, run } = sandbox();
  const dir = path.join(home, ".claude/skills");
  fs.mkdirSync(dir, { recursive: true });
  // state left by a copy that failed after the manifest was written
  fs.writeFileSync(path.join(dir, ".sdlc-skills.json"), JSON.stringify({ version: "0.1.0", skills: SKILLS }));
  fs.mkdirSync(path.join(dir, SKILLS[0]));
  const r = run("install", "--agent", "claude", "--global");
  assert.equal(r.status, 0, r.stderr);
  for (const s of SKILLS) assert.ok(fs.existsSync(path.join(dir, s, "SKILL.md")));
});

test("copies keep file modes", () => {
  const { home, run } = sandbox();
  run("install", "--agent", "claude", "--global");
  const src = path.join(ROOT, "skills/sdlc-config/scripts/doctor.py");
  const dst = path.join(home, ".claude/skills/sdlc-config/scripts/doctor.py");
  assert.equal(fs.statSync(dst).mode, fs.statSync(src).mode);
});

test("does not overwrite foreign folders without --force, replaces symlinks with it", () => {
  const { home, run } = sandbox();
  const dir = path.join(home, ".claude/skills");
  fs.mkdirSync(dir, { recursive: true });
  const target = fs.mkdtempSync(path.join(os.tmpdir(), "sdlc-skills-link-"));
  fs.writeFileSync(path.join(target, "keep.txt"), "x");
  fs.symlinkSync(target, path.join(dir, "sdlc-config"));

  const r1 = run("install", "--agent", "claude", "--global");
  assert.notEqual(r1.status, 0);
  assert.match(r1.stderr, /sdlc-config/);
  assert.ok(fs.lstatSync(path.join(dir, "sdlc-config")).isSymbolicLink());

  const r2 = run("install", "--agent", "claude", "--global", "--force");
  assert.equal(r2.status, 0, r2.stderr);
  assert.ok(!fs.lstatSync(path.join(dir, "sdlc-config")).isSymbolicLink());
  assert.ok(fs.existsSync(path.join(target, "keep.txt")), "symlink target must survive");
});

test("update reinstalls owned folders, removes dropped skills, keeps others", () => {
  const { home, run } = sandbox();
  run("install", "--agent", "claude", "--global");
  const dir = path.join(home, ".claude/skills");
  const m = manifest(dir);
  m.version = "0.0.1";
  m.skills.push("sdlc-old-skill");
  fs.writeFileSync(path.join(dir, ".sdlc-skills.json"), JSON.stringify(m));
  fs.mkdirSync(path.join(dir, "sdlc-old-skill"));
  fs.mkdirSync(path.join(dir, "my-own-skill"));

  const r = run("update", "--global");
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /was 0\.0\.1/);
  assert.ok(!fs.existsSync(path.join(dir, "sdlc-old-skill")));
  assert.ok(fs.existsSync(path.join(dir, "my-own-skill")));
});

test("dry run changes nothing", () => {
  const { home, cwd, run } = sandbox();
  for (const scope of ["--project", "--global"]) {
    const r = run("install", "--agent", "all", scope, "--dry-run");
    assert.equal(r.status, 0, r.stderr);
  }
  assert.ok(!fs.existsSync(path.join(home, ".claude")));
  assert.deepEqual(fs.readdirSync(cwd), []);
});

test("uninstall removes only what it installed", () => {
  const { home, run } = sandbox();
  run("install", "--agent", "claude,codex", "--global");
  fs.mkdirSync(path.join(home, ".claude/skills/my-own-skill"));
  const r = run("uninstall", "--global");
  assert.equal(r.status, 0, r.stderr);
  assert.deepEqual(fs.readdirSync(path.join(home, ".claude/skills")), ["my-own-skill"]);
  assert.deepEqual(fs.readdirSync(path.join(home, ".agents/skills")), []);
});

test("custom --dir and unknown agent", () => {
  const { home, run } = sandbox();
  const r = run("install", "--dir", "~/elsewhere/skills");
  assert.equal(r.status, 0, r.stderr);
  assert.ok(fs.existsSync(path.join(home, "elsewhere/skills/sdlc-config/SKILL.md")));
  const bad = run("install", "--agent", "nope");
  assert.notEqual(bad.status, 0);
  assert.match(bad.stderr, /unknown agent/);
});

test("list shows every agent", () => {
  const { run } = sandbox();
  const r = run("list");
  assert.equal(r.status, 0, r.stderr);
  for (const id of ["claude", "antigravity", "codex", "opencode", "pi", "qwen", "kilocode"]) assert.match(r.stdout, new RegExp(`^${id}\\b`, "m"));
});

// A copy of the package at a Homebrew-like path, without the skills (help needs none).
function brewCopy() {
  const root = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "sdlc-skills-brew-")), "Cellar", "sdlc-skills", "1.0.0", "libexec");
  fs.mkdirSync(path.join(root, "cli"), { recursive: true });
  fs.copyFileSync(CLI, path.join(root, "cli", "sdlc-skills.js"));
  fs.copyFileSync(path.join(ROOT, "package.json"), path.join(root, "package.json"));
  return path.join(root, "cli", "sdlc-skills.js");
}

test("help shows npx for any launcher but Homebrew", () => {
  for (const npm_command of ["exec", undefined]) {
    const env = { ...process.env, npm_command };
    if (npm_command === undefined) delete env.npm_command;
    const out = execFileSync(process.execPath, [CLI, "--help"], { encoding: "utf8", env });
    assert.match(out, /^  npx sdlc-skills install /m);
    assert.match(out, /^  npx sdlc-skills@latest update /m);
    assert.doesNotMatch(out, /brew upgrade/);
  }
});

test("help shows the bare command when installed by Homebrew", () => {
  const out = execFileSync(process.execPath, [brewCopy(), "--help"], { encoding: "utf8" });
  assert.match(out, /^  sdlc-skills install /m);
  assert.match(out, /^  sdlc-skills update /m);
  assert.match(out, /brew upgrade sdlc-skills/);
  assert.doesNotMatch(out, /npx/);
});

test("not-installed hint names the command for the launcher", () => {
  const { run } = sandbox();
  assert.match(run("update").stderr, /Run: npx sdlc-skills install/);
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), "sdlc-skills-proj-"));
  const r = spawnSync(process.execPath, [brewCopy(), "update"], { cwd, encoding: "utf8" });
  assert.match(r.stderr, /Run: sdlc-skills install\b/);
});
