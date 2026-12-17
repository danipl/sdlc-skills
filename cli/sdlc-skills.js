#!/usr/bin/env node
// sdlc-skills installer: copies the skills in this package into the folder
// each coding agent reads skills from. No dependencies; Node 18 or later.

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PKG_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SKILLS_SRC = path.join(PKG_ROOT, "skills");
const PKG = JSON.parse(fs.readFileSync(path.join(PKG_ROOT, "package.json"), "utf8"));
const MANIFEST = ".sdlc-skills.json";
const SKIP = new Set(["__pycache__", ".DS_Store"]);

const home = () => os.homedir();
const claudeHome = () => process.env.CLAUDE_CONFIG_DIR || path.join(home(), ".claude");

// Each agent: where its skills live (global and per project), and how to
// tell that it is installed on this machine. Detection never looks at a
// folder this installer creates, so an install does not fake a detection.
const AGENTS = {
  claude: {
    name: "Claude Code",
    aliases: ["claude-code"],
    global: () => path.join(claudeHome(), "skills"),
    project: ".claude/skills",
    detect: () => [
      path.join(home(), ".claude.json"),
      path.join(claudeHome(), ".claude.json"),
      path.join(claudeHome(), "settings.json"),
      path.join(claudeHome(), "projects"),
    ],
  },
  antigravity: {
    name: "Antigravity",
    aliases: ["agy", "gemini"],
    global: () => path.join(home(), ".gemini", "config", "skills"),
    project: ".agents/skills",
    detect: () => [path.join(home(), ".gemini", "antigravity")],
  },
  codex: {
    name: "Codex",
    aliases: [],
    global: () => path.join(home(), ".agents", "skills"),
    project: ".agents/skills",
    detect: () => [process.env.CODEX_HOME || path.join(home(), ".codex")],
  },
  opencode: {
    name: "OpenCode",
    aliases: [],
    global: () => path.join(home(), ".agents", "skills"),
    project: ".agents/skills",
    detect: () => [path.join(process.env.XDG_CONFIG_HOME || path.join(home(), ".config"), "opencode")],
  },
  pi: {
    name: "Pi",
    aliases: [],
    global: () => path.join(home(), ".agents", "skills"),
    project: ".agents/skills",
    detect: () => [path.join(home(), ".pi")],
  },
  qwen: {
    name: "Qwen Code",
    aliases: ["qwen-code"],
    global: () => path.join(home(), ".agents", "skills"),
    project: ".agents/skills",
    detect: () => [path.join(home(), ".qwen")],
  },
  kilocode: {
    name: "Kilo Code",
    aliases: ["kilo"],
    global: () => path.join(home(), ".agents", "skills"),
    project: ".agents/skills",
    detect: () => [path.join(home(), ".kilocode"), path.join(process.env.XDG_CONFIG_HOME || path.join(home(), ".config"), "kilo")],
  },
};

// Help and hints show `sdlc-skills` only when this runs from a Homebrew
// install, where that command is on the PATH. Every other launcher (npx,
// pnpm dlx, yarn dlx, bunx, a clone) gets `npx sdlc-skills`, which works everywhere.
const VIA_BREW = /[\\/]Cellar[\\/]sdlc-skills[\\/]/.test(PKG_ROOT);
const CMD = VIA_BREW ? "sdlc-skills" : "npx sdlc-skills";
const UPDATE_CMD = VIA_BREW ? "sdlc-skills update" : "npx sdlc-skills@latest update";

const HELP = `sdlc-skills ${PKG.version}: install the sdlc skills for your coding agents.

Usage:
  ${CMD} install   [--agent <ids>] [--global] [--dir <path>] [--force] [--dry-run]
  ${UPDATE_CMD} [--global] [--dir <path>] [--dry-run]
                  (updates the current project; pass --global or --dir to update those)${VIA_BREW ? "\n                  (get the new version first: brew upgrade sdlc-skills)" : ""}
  ${CMD} uninstall [--agent <ids>] [--global] [--dir <path>] [--dry-run]
  ${CMD} list      [--global]

Options:
  --agent <ids>   Comma-separated agents, or "all". Default: the agents found on this machine.
                  Agents: ${Object.keys(AGENTS).join(", ")}
  --project       Install into the current project, the folder you run this in (default).
  --global        Install for every project, in your home folder, instead.
  --dir <path>    Install into this skills folder, for any other agent.
  --force         Replace skill folders that this tool did not install (for example old symlinks).
  --dry-run       Show what would change and change nothing.
  -h, --help      Show this help.
  -v, --version   Show the version.

Examples:
  ${CMD} install --agent claude
  ${CMD} install --agent claude,codex,antigravity
  ${CMD} install --agent all --global
`;

function fail(msg) {
  console.error(`error: ${msg}`);
  process.exit(1);
}

function parseArgs(argv) {
  const opts = { command: null, agents: null, scope: "project", scopeSet: false, dir: null, force: false, dryRun: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const value = () => {
      if (a.includes("=")) return a.slice(a.indexOf("=") + 1);
      const v = argv[++i];
      if (!v || v.startsWith("-")) fail(`${a} needs a value`);
      return v;
    };
    if (a === "-h" || a === "--help") opts.command = "help";
    else if (a === "-v" || a === "--version") opts.command = "version";
    else if (a === "--agent" || a === "-a" || a.startsWith("--agent=")) {
      opts.agents = (opts.agents || []).concat(value().split(",").map((s) => s.trim()).filter(Boolean));
    } else if (a === "--global" || a === "-g") Object.assign(opts, { scope: "global", scopeSet: true });
    else if (a === "--project" || a === "-p") Object.assign(opts, { scope: "project", scopeSet: true });
    else if (a === "--dir" || a.startsWith("--dir=")) opts.dir = path.resolve(value().replace(/^~(?=$|\/)/, home()));
    else if (a === "--force" || a === "-f") opts.force = true;
    else if (a === "--dry-run" || a === "-n") opts.dryRun = true;
    else if (a.startsWith("-")) fail(`unknown option ${a} (see --help)`);
    else if (!opts.command) opts.command = a;
    else fail(`unexpected argument ${a} (see --help)`);
  }
  return opts;
}

function resolveAgentId(id) {
  const key = id.toLowerCase();
  if (AGENTS[key]) return key;
  for (const [k, a] of Object.entries(AGENTS)) if (a.aliases.includes(key)) return k;
  fail(`unknown agent "${id}". Known agents: ${Object.keys(AGENTS).join(", ")}, or use --dir <path>`);
}

const isDetected = (id) => AGENTS[id].detect().some((p) => fs.existsSync(p));

function pickAgents(opts) {
  if (opts.agents) {
    if (opts.agents.some((a) => a.toLowerCase() === "all")) return Object.keys(AGENTS);
    return [...new Set(opts.agents.map(resolveAgentId))];
  }
  const found = Object.keys(AGENTS).filter(isDetected);
  if (!found.length) {
    fail(`no supported agent found on this machine. Choose one with --agent (${Object.keys(AGENTS).join(", ")}) or use --dir <path>`);
  }
  console.log(`Agents found: ${found.map((id) => AGENTS[id].name).join(", ")}`);
  return found;
}

// Several agents share one folder (for example ~/.agents/skills), so group
// agents by target folder and touch each folder once.
function targets(opts, agentIds) {
  if (opts.dir) return [{ dir: opts.dir, agents: ["custom folder"] }];
  const dirOf = (a) => (opts.scope === "project" ? path.resolve(process.cwd(), a.project) : a.global());
  const dirs = [...new Set(agentIds.map((id) => dirOf(AGENTS[id])))];
  // Name every agent that reads the folder, not only the ones asked for:
  // a change there affects all of them.
  return dirs.map((dir) => ({
    dir,
    agents: Object.values(AGENTS).filter((a) => dirOf(a) === dir).map((a) => a.name),
  }));
}

function allKnownDirs(opts) {
  if (opts.dir) return [{ dir: opts.dir, agents: ["custom folder"] }];
  return targets({ ...opts, dir: null }, Object.keys(AGENTS));
}

const shippedSkills = () =>
  fs.readdirSync(SKILLS_SRC, { withFileTypes: true })
    .filter((d) => d.isDirectory() && fs.existsSync(path.join(SKILLS_SRC, d.name, "SKILL.md")))
    .map((d) => d.name)
    .sort();

// fs.cpSync is experimental before Node 22, so copy by hand.
function copyDir(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const e of fs.readdirSync(src, { withFileTypes: true })) {
    if (SKIP.has(e.name)) continue;
    const from = path.join(src, e.name);
    const to = path.join(dest, e.name);
    if (e.isDirectory()) copyDir(from, to);
    else if (e.isFile()) {
      fs.copyFileSync(from, to);
      fs.chmodSync(to, fs.statSync(from).mode);
    }
  }
}

function writeManifest(dir, skills) {
  const manifest = { name: PKG.name, version: PKG.version, installedAt: new Date().toISOString(), skills };
  fs.writeFileSync(path.join(dir, MANIFEST), JSON.stringify(manifest, null, 2) + "\n");
}

function readManifest(dir) {
  try {
    return JSON.parse(fs.readFileSync(path.join(dir, MANIFEST), "utf8"));
  } catch {
    return null;
  }
}

const tilde = (p) => (p.startsWith(home() + path.sep) ? "~" + p.slice(home().length) : p);

function installInto({ dir, agents }, opts) {
  const skills = shippedSkills();
  const previous = readManifest(dir);
  const owned = new Set(previous?.skills || []);
  const label = `${tilde(dir)} (${agents.join(", ")})`;

  const conflicts = skills.filter((s) => {
    const p = path.join(dir, s);
    return !owned.has(s) && (fs.existsSync(p) || isLink(p));
  });
  if (conflicts.length && !opts.force) {
    console.error(`\n${label}\n  skipped: these folders exist and were not installed by sdlc-skills: ${conflicts.join(", ")}`);
    console.error("  Remove them, or run again with --force to replace them.");
    return false;
  }

  const removed = [...owned].filter((s) => !skills.includes(s));
  const from = previous?.version ? ` (was ${previous.version})` : "";
  console.log(`\n${label}\n  ${opts.dryRun ? "would install" : "installing"} ${skills.length} skills, version ${PKG.version}${from}`);
  if (removed.length) console.log(`  ${opts.dryRun ? "would remove" : "removing"} skills no longer shipped: ${removed.join(", ")}`);
  if (opts.dryRun) return true;

  fs.mkdirSync(dir, { recursive: true });
  // Claim every folder before touching it, so a copy that fails halfway
  // leaves folders this tool still owns and a re-run can finish the job.
  writeManifest(dir, [...new Set([...owned, ...skills])].sort());
  for (const s of removed) fs.rmSync(path.join(dir, s), { recursive: true, force: true });
  for (const s of skills) {
    const dest = path.join(dir, s);
    fs.rmSync(dest, { recursive: true, force: true }); // removes a symlink itself, not its target
    copyDir(path.join(SKILLS_SRC, s), dest);
  }
  writeManifest(dir, skills);
  return true;
}

function isLink(p) {
  try {
    return fs.lstatSync(p).isSymbolicLink();
  } catch {
    return false;
  }
}

function uninstallFrom({ dir, agents }, opts) {
  const m = readManifest(dir);
  if (!m) return false;
  console.log(`\n${tilde(dir)} (${agents.join(", ")})\n  ${opts.dryRun ? "would remove" : "removing"} ${m.skills.length} skills, version ${m.version}`);
  if (opts.dryRun) return true;
  for (const s of m.skills) fs.rmSync(path.join(dir, s), { recursive: true, force: true });
  fs.rmSync(path.join(dir, MANIFEST), { force: true });
  return true;
}

// The default scope is the project, so say where the skills go when the
// user did not choose one.
function warnDefaultScope() {
  console.warn(
    `Note: installing into this project only (${process.cwd()}).\n` +
      "      To install for every project, in your home folder, run again with --global."
  );
}

function main() {
  const opts = parseArgs(process.argv.slice(2));
  switch (opts.command) {
    case null:
    case "help":
      console.log(HELP);
      return;
    case "version":
      console.log(PKG.version);
      return;
    case "install":
    case "i":
    case "add": {
      if (!opts.dir && !opts.scopeSet) warnDefaultScope();
      const list = targets(opts, opts.dir ? [] : pickAgents(opts));
      const ok = list.map((t) => installInto(t, opts)).filter(Boolean).length;
      if (ok && !opts.dryRun) console.log(`\nDone. Restart your agent, then open ${opts.scope === "project" && !opts.dir ? "this" : "a"} project and say: set up sdlc for this project`);
      if (ok < list.length) process.exit(1);
      return;
    }
    case "update":
    case "upgrade": {
      if (opts.agents) fail("update needs no --agent: it updates every folder where sdlc-skills is installed");
      const list = allKnownDirs(opts).filter((t) => readManifest(t.dir));
      if (!list.length) fail(`sdlc-skills is not installed ${opts.scope === "project" ? "in this project" : "globally"}. Run: ${CMD} install${opts.scope === "global" ? " --global" : ""}`);
      // Folders this tool installed are owned, so no conflicts are expected here.
      const ok = list.map((t) => installInto(t, opts)).filter(Boolean).length;
      if (ok < list.length) process.exit(1);
      return;
    }
    case "uninstall":
    case "remove":
    case "rm": {
      const list = opts.agents || opts.dir ? targets(opts, opts.dir ? [] : pickAgents(opts)) : allKnownDirs(opts);
      const n = list.map((t) => uninstallFrom(t, opts)).filter(Boolean).length;
      if (!n) console.log("Nothing to remove: sdlc-skills is not installed in these folders.");
      return;
    }
    case "list":
    case "ls":
    case "status": {
      console.log(`sdlc-skills ${PKG.version} (${opts.scope === "project" ? "project: " + process.cwd() : "global"})\n`);
      const rows = Object.entries(AGENTS).map(([id, a]) => {
        const dir = opts.scope === "project" ? path.resolve(process.cwd(), a.project) : a.global();
        const m = readManifest(dir);
        return [id, isDetected(id) ? "yes" : "no", m ? m.version : "-", tilde(dir)];
      });
      const head = ["agent", "found", "installed", "folder"];
      const w = head.map((h, i) => Math.max(h.length, ...rows.map((r) => r[i].length)));
      for (const r of [head, ...rows]) console.log(r.map((c, i) => c.padEnd(w[i])).join("  ").trimEnd());
      return;
    }
    default:
      fail(`unknown command "${opts.command}" (see --help)`);
  }
}

main();
