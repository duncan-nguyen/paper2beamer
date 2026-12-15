#!/usr/bin/env node

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import readline from "node:readline/promises";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const PKG_ROOT = path.resolve(__dirname, "..");
const SKILL_SRC = path.join(PKG_ROOT, "paper2beamer");

const LATEX_TEMP_EXTS = new Set([
  ".aux",
  ".log",
  ".toc",
  ".nav",
  ".out",
  ".snm",
  ".gz",
]);

function shouldCopySkillEntry(srcPath) {
  const base = path.basename(srcPath);
  if (base === "__pycache__" || base === ".DS_Store") return false;
  if (base.endsWith(".synctex.gz")) return false;
  const ext = path.extname(base);
  if (LATEX_TEMP_EXTS.has(ext) && base.startsWith("template.")) return false;
  if (base === "template.pdf") return false;
  return true;
}

const TARGETS = {
  claude: {
    label: "Claude Code",
    supportsGlobal: true,
    getDest: (cwd, isGlobal) =>
      isGlobal
        ? path.join(os.homedir(), ".claude", "skills", "paper2beamer")
        : path.join(cwd, ".claude", "skills", "paper2beamer"),
    install: (dest, opts) => copyDir(SKILL_SRC, dest, opts),
  },
  antigravity: {
    label: "Google Antigravity",
    supportsGlobal: true,
    getDest: (cwd, isGlobal) =>
      isGlobal
        ? path.join(os.homedir(), ".gemini", "config", "skills", "paper2beamer")
        : path.join(cwd, ".agents", "skills", "paper2beamer"),
    install: (dest, opts) => copyDir(SKILL_SRC, dest, opts),
  },
  codex: {
    label: "OpenAI Codex CLI",
    supportsGlobal: true,
    getDest: (cwd, isGlobal) =>
      isGlobal
        ? path.join(os.homedir(), ".codex", "skills", "paper2beamer")
        : path.join(cwd, ".codex", "skills", "paper2beamer"),
    install: (dest, opts) => copyDir(SKILL_SRC, dest, opts),
  },
  agents: {
    label: "Universal (.agents/skills)",
    supportsGlobal: true,
    getDest: (cwd, isGlobal) =>
      isGlobal
        ? path.join(os.homedir(), ".agents", "skills", "paper2beamer")
        : path.join(cwd, ".agents", "skills", "paper2beamer"),
    install: (dest, opts) => copyDir(SKILL_SRC, dest, opts),
  },
  cursor: {
    label: "Cursor (.cursor/rules)",
    supportsGlobal: false,
    getDest: (cwd) => path.join(cwd, ".cursor", "rules", "paper2beamer.mdc"),
    install: (dest, opts) =>
      copyFile(
        path.join(PKG_ROOT, ".cursor", "rules", "paper2beamer.mdc"),
        dest,
        opts
      ),
  },
  cline: {
    label: "Cline (.clinerules)",
    supportsGlobal: false,
    getDest: (cwd) => path.join(cwd, ".clinerules", "paper2beamer.md"),
    install: (dest, opts) =>
      copyFile(
        path.join(PKG_ROOT, ".clinerules", "paper2beamer.md"),
        dest,
        opts
      ),
  },
  copilot: {
    label: "GitHub Copilot (.github/copilot-instructions.md)",
    supportsGlobal: false,
    getDest: (cwd) => path.join(cwd, ".github", "copilot-instructions.md"),
    install: (dest, opts) =>
      copyFile(
        path.join(PKG_ROOT, ".github", "copilot-instructions.md"),
        dest,
        { ...opts, protectExisting: true }
      ),
  },
};

function copyDir(src, dest, { force, dryRun }) {
  if (fs.existsSync(dest) && !force) {
    return { status: "skipped", reason: "already exists (pass --force to overwrite)" };
  }
  if (!dryRun) {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.cpSync(src, dest, {
      recursive: true,
      force: true,
      filter: shouldCopySkillEntry,
    });
  }
  return { status: dryRun ? "dry-run" : "installed" };
}

function copyFile(src, dest, { force, dryRun, protectExisting }) {
  if (fs.existsSync(dest) && (!force || protectExisting)) {
    if (protectExisting && !force) {
      return {
        status: "skipped",
        reason: "already exists (pass --force to overwrite)",
      };
    }
    if (!force) {
      return {
        status: "skipped",
        reason: "already exists (pass --force to overwrite)",
      };
    }
  }
  if (!dryRun) {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.copyFileSync(src, dest);
  }
  return { status: dryRun ? "dry-run" : "installed" };
}

function printHelp() {
  console.log(`paper2beamer — Install Beamer LaTeX skill & IDE rules for AI coding agents

Usage:
  npx github:duncan-nguyen/paper2beamer [options]
  npx paper2beamer [options]

Agent Targets:
  --claude               Claude Code skill (~/.claude/skills or .claude/skills)
  --antigravity, --agy   Google Antigravity skill (~/.gemini/config/skills or .agents/skills)
  --codex                OpenAI Codex CLI skill (~/.codex/skills or .codex/skills)
  --agents               Universal .agents/skills directory
  --cursor               Cursor rule (.cursor/rules/paper2beamer.mdc, project-only)
  --cline                Cline rule (.clinerules/paper2beamer.md, project-only)
  --copilot              GitHub Copilot (.github/copilot-instructions.md, project-only)
  --all                  Install for all applicable targets

Options:
  -g, --global           Install into user home directory (for skills)
  -f, --force            Overwrite existing files
  -y, --yes              Non-interactive mode (defaults to --agents if no target given)
  --dry-run              Show what would be installed without writing files
  -h, --help             Show this help message

Alternative CLI installs:
  npx skills add duncan-nguyen/paper2beamer
  claude plugin marketplace add duncan-nguyen/paper2beamer && claude plugin install paper2beamer@paper2beamer
`);
}

function parseArgs(argv) {
  const opts = {
    targets: new Set(),
    global: false,
    force: false,
    yes: false,
    dryRun: false,
    help: false,
  };

  for (const arg of argv) {
    switch (arg) {
      case "install":
        break;
      case "--claude":
        opts.targets.add("claude");
        break;
      case "--antigravity":
      case "--agy":
        opts.targets.add("antigravity");
        break;
      case "--codex":
        opts.targets.add("codex");
        break;
      case "--agents":
        opts.targets.add("agents");
        break;
      case "--cursor":
        opts.targets.add("cursor");
        break;
      case "--cline":
        opts.targets.add("cline");
        break;
      case "--copilot":
        opts.targets.add("copilot");
        break;
      case "--all":
        for (const key of Object.keys(TARGETS)) opts.targets.add(key);
        break;
      case "-g":
      case "--global":
        opts.global = true;
        break;
      case "-f":
      case "--force":
        opts.force = true;
        break;
      case "-y":
      case "--yes":
        opts.yes = true;
        break;
      case "--dry-run":
        opts.dryRun = true;
        break;
      case "-h":
      case "--help":
        opts.help = true;
        break;
      default:
        console.error(`Unknown option: ${arg}`);
        opts.help = true;
        process.exitCode = 1;
        return opts;
    }
  }
  return opts;
}

async function promptInteractive(opts) {
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout,
  });
  try {
    console.log("Select coding agent(s) to install paper2beamer for:");
    console.log("  1) Claude Code");
    console.log("  2) Google Antigravity");
    console.log("  3) OpenAI Codex CLI");
    console.log("  4) Universal (.agents/skills)");
    console.log("  5) Cursor / Cline / Copilot (project rules)");
    console.log("  6) All skill targets (Claude, Antigravity, Codex, .agents)");
    const answer = (await rl.question("Choice [1-6, comma-separated, default 6]: ")).trim();
    const picks = answer ? answer.split(",").map((s) => s.trim()) : ["6"];
    for (const pick of picks) {
      if (pick === "1") opts.targets.add("claude");
      else if (pick === "2") opts.targets.add("antigravity");
      else if (pick === "3") opts.targets.add("codex");
      else if (pick === "4") opts.targets.add("agents");
      else if (pick === "5") {
        opts.targets.add("cursor");
        opts.targets.add("cline");
        opts.targets.add("copilot");
      } else if (pick === "6") {
        opts.targets.add("claude");
        opts.targets.add("antigravity");
        opts.targets.add("codex");
        opts.targets.add("agents");
      }
    }

    if (!opts.global) {
      const scope = (await rl.question("Install globally in home dir? [Y/n]: ")).trim().toLowerCase();
      opts.global = scope === "" || scope === "y" || scope === "yes";
    }
  } finally {
    rl.close();
  }
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (opts.help) {
    printHelp();
    return;
  }

  if (opts.targets.size === 0) {
    if (opts.yes) {
      opts.targets.add("agents");
    } else if (process.stdin.isTTY) {
      await promptInteractive(opts);
    } else {
      printHelp();
      return;
    }
  }

  const cwd = process.cwd();
  const seenDests = new Set();

  for (const key of opts.targets) {
    const target = TARGETS[key];
    if (!target) continue;
    if (opts.global && !target.supportsGlobal) {
      console.log(`- ${target.label}: skipped (project-level only)`);
      continue;
    }
    const dest = target.getDest(cwd, opts.global);
    if (seenDests.has(dest)) continue;
    seenDests.add(dest);

    const res = target.install(dest, { force: opts.force, dryRun: opts.dryRun });
    if (res.status === "installed") {
      console.log(`+ ${target.label}: installed -> ${dest}`);
    } else if (res.status === "dry-run") {
      console.log(`~ ${target.label}: would install -> ${dest}`);
    } else {
      console.log(`- ${target.label}: skipped (${res.reason}) -> ${dest}`);
    }
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
