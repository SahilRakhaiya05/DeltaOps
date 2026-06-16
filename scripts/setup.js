#!/usr/bin/env node
/**
 * One-command setup for DeltaOps + UiPath CLI skills.
 */
const { execSync, spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const os = require("os");

const root = path.resolve(__dirname, "..");

function resolveUip() {
  const where = spawnSync(process.platform === "win32" ? "where" : "which", ["uip"], { encoding: "utf8" });
  if (where.status === 0) return "uip";
  if (process.platform === "win32") {
    const npmUip = path.join(process.env.APPDATA || "", "npm", "uip.cmd");
    if (fs.existsSync(npmUip)) return `"${npmUip}"`;
  }
  return null;
}

function run(cmd, opts = {}) {
  console.log(`\n> ${cmd}`);
  try {
    execSync(cmd, { stdio: "inherit", cwd: root, shell: true, ...opts });
    return true;
  } catch {
    return false;
  }
}

function which(bin) {
  const r = spawnSync(process.platform === "win32" ? "where" : "which", [bin], { encoding: "utf8" });
  return r.status === 0;
}

console.log("╔══════════════════════════════════════════════════╗");
console.log("║  DeltaOps — UiPath Maestro Case Setup            ║");
console.log("╚══════════════════════════════════════════════════╝");

if (!which("node")) {
  console.error("Node.js required. Install LTS from https://nodejs.org/");
  process.exit(1);
}

let uip = resolveUip();
if (!uip) {
  console.log("\nInstalling @uipath/cli globally…");
  if (!run("npm install -g @uipath/cli")) {
    console.error("Failed to install @uipath/cli");
    process.exit(1);
  }
  uip = resolveUip();
}

if (uip) run(`${uip} --version`);

console.log("\n--- Python dependencies ---");
if (which("python")) run("python -m pip install -r requirements.txt");
else if (which("python3")) run("python3 -m pip install -r requirements.txt");

console.log("\n--- Maestro Case full setup ---");
if (which("python")) run("python scripts/setup_maestro.py");
else run("python3 scripts/setup_maestro.py");

console.log("\n✅ Setup complete. Next steps:");
console.log("   1. uip login          (Automation Cloud — required for publish/deploy)");
console.log("   2. npm run start");
console.log("   3. Open http://localhost:8000");