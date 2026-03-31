#!/usr/bin/env node

import { execSync } from "child_process";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const srcRoot = path.resolve(__dirname);

// ── Helpers ──────────────────────────────────────────────────────────

function log(msg) {
  console.log(`\x1b[36m❯\x1b[0m ${msg}`);
}

function success(msg) {
  console.log(`\x1b[32m✔\x1b[0m ${msg}`);
}

function warn(msg) {
  console.log(`\x1b[33m⚠\x1b[0m ${msg}`);
}

function error(msg) {
  console.log(`\x1b[31m✖\x1b[0m ${msg}`);
  process.exit(1);
}

function copyRecursive(src, dest) {
  if (!fs.existsSync(src)) return 0;
  const stat = fs.statSync(src);
  if (stat.isDirectory()) {
    let count = 0;
    fs.mkdirSync(dest, { recursive: true });
    for (const entry of fs.readdirSync(src)) {
      count += copyRecursive(path.join(src, entry), path.join(dest, entry));
    }
    return count;
  } else {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.copyFileSync(src, dest);
    return 1;
  }
}

function prompt(question, choices) {
  console.log(`\n\x1b[1m${question}\x1b[0m\n`);
  choices.forEach((c, i) => {
    const label = c.value ? `${c.label} \x1b[2m(${c.value})\x1b[0m` : c.label;
    console.log(`  \x1b[36m${i + 1}.\x1b[0m ${label}`);
  });
  console.log();

  const idx = parseInt(
    execSync(`read -p "  Select [1-${choices.length}]: " val && echo "$val"`, {
      shell: "/bin/bash",
      stdio: ["inherit", "pipe", "inherit"],
      encoding: "utf-8",
    }).trim()
  );

  if (isNaN(idx) || idx < 1 || idx > choices.length) {
    error("Invalid selection.");
  }
  return choices[idx - 1].key;
}

function yesNo(question) {
  const answer = execSync(`read -p "  ${question} [y/N]: " val && echo "$val"`, {
    shell: "/bin/bash",
    stdio: ["inherit", "pipe", "inherit"],
    encoding: "utf-8",
  }).trim().toLowerCase();
  return answer === "y" || answer === "yes";
}

// ── Available components ─────────────────────────────────────────────

const components = {
  skills: {
    label: "Skills (11 slash commands)",
    src: ".claude/skills",
    dest: ".claude/skills",
    count: () => fs.readdirSync(path.join(srcRoot, ".claude", "skills")).filter(d => fs.statSync(path.join(srcRoot, ".claude", "skills", d)).isDirectory()).length,
  },
  rules: {
    label: "Rules (11 auto-loaded rules)",
    src: ".claude/rules",
    dest: ".claude/rules",
    count: () => fs.readdirSync(path.join(srcRoot, ".claude", "rules")).filter(f => f.endsWith(".md")).length,
  },
  docs: {
    label: "Knowledge Docs (10 reference files)",
    src: "docs",
    dest: "docs",
    count: () => fs.readdirSync(path.join(srcRoot, "docs")).filter(f => f.endsWith(".md")).length,
  },
  templates: {
    label: "Templates (4 starter projects)",
    src: "templates",
    dest: "templates",
    count: () => fs.readdirSync(path.join(srcRoot, "templates")).filter(d => fs.statSync(path.join(srcRoot, "templates", d)).isDirectory()).length,
  },
};

// ── Main ─────────────────────────────────────────────────────────────

function main() {
  const targetDir = process.cwd();
  const claudeDir = path.join(targetDir, ".claude");

  console.log();
  console.log("\x1b[1m\x1b[35m");
  console.log("  ╔═══════════════════════════════════════════╗");
  console.log("  ║   AI-Cookbook for Claude Code            ║");
  console.log("  ║   Production-ready AI engineering kit     ║");
  console.log("  ╚═══════════════════════════════════════════╝");
  console.log("\x1b[0m");

  log(`Target: ${targetDir}`);

  // Check if .claude exists
  const hasClaude = fs.existsSync(claudeDir);
  if (hasClaude) {
    warn("Existing .claude/ directory found — files will be merged.");
  }

  // ── Step 1: CLAUDE.md ────────────────────────────────────────────

  const claudeMdSrc = path.join(srcRoot, ".claude", "CLAUDE.md");
  const claudeMdDest = path.join(claudeDir, "CLAUDE.md");

  if (fs.existsSync(claudeMdSrc)) {
    if (fs.existsSync(claudeMdDest)) {
      const overwrite = yesNo("CLAUDE.md already exists. Overwrite with AI-Cookbook version?");
      if (overwrite) {
        fs.mkdirSync(path.dirname(claudeMdDest), { recursive: true });
        fs.copyFileSync(claudeMdSrc, claudeMdDest);
        success("CLAUDE.md overwritten.");
      } else {
        log("Keeping existing CLAUDE.md — appending AI-Cookbook reference.");
        const ref = "\n## AI-Cookbook\n\n> See @docs/ for AI engineering knowledge.\n> Skills loaded from .claude/skills/ — invoke with /command-name.\n";
        fs.appendFileSync(claudeMdDest, ref);
        success("AI-Cookbook reference appended to CLAUDE.md.");
      }
    } else {
      fs.mkdirSync(path.dirname(claudeMdDest), { recursive: true });
      fs.copyFileSync(claudeMdSrc, claudeMdDest);
      success("CLAUDE.md created.");
    }
  }

  // ── Step 2: Choose what to install ───────────────────────────────

  const mode = prompt("What do you want to install?", [
    { key: "all", label: "Everything — skills, rules, docs, templates" },
    { key: "core", label: "Core only — skills + rules (recommended)" },
    { key: "pick", label: "Let me pick individual components" },
  ]);

  let selected;

  if (mode === "all") {
    selected = Object.keys(components);
  } else if (mode === "core") {
    selected = ["skills", "rules"];
  } else {
    selected = [];
    for (const [key, comp] of Object.entries(components)) {
      const count = comp.count();
      if (yesNo(`Install ${comp.label}? (${count} items)`)) {
        selected.push(key);
      }
    }
    if (selected.length === 0) {
      error("Nothing selected. Exiting.");
    }
  }

  // ── Step 3: Copy files ───────────────────────────────────────────

  let totalFiles = 0;

  for (const key of selected) {
    const comp = components[key];
    const src = path.join(srcRoot, comp.src);
    const dest = path.join(targetDir, comp.dest);

    if (!fs.existsSync(src)) {
      warn(`${comp.label}: source not found, skipping.`);
      continue;
    }

    const count = copyRecursive(src, dest);
    totalFiles += count;
    success(`${comp.label}: ${count} files installed.`);
  }

  // ── Step 4: Summary ──────────────────────────────────────────────

  console.log();
  console.log("\x1b[1m\x1b[32m  Installation complete!\x1b[0m");
  console.log(`\x1b[2m  ${totalFiles} files installed to ${targetDir}\x1b[0m`);
  console.log();
  console.log("  Quick start:");
  console.log("  \x1b[36m  /ai-architect\x1b[0m    — Design an AI system");
  console.log("  \x1b[36m  /rag-setup\x1b[0m       — Build a RAG pipeline");
  console.log("  \x1b[36m  /agent-design\x1b[0m    — Design a multi-agent system");
  console.log("  \x1b[36m  /prompt-review\x1b[0m   — Analyze and improve prompts");
  console.log("  \x1b[36m  /cost-analyze\x1b[0m    — Analyze LLM costs");
  console.log();
  console.log("\x1b[2m  Rules load automatically when matching files are open.\x1b[0m");
  console.log("\x1b[2m  Docs load on-demand when skills reference them.\x1b[0m");
  console.log();
}

main();
