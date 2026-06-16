#!/usr/bin/env node
/**
 * Cross-platform wrapper for `uip` — resolves Windows %APPDATA%\\npm\\uip.cmd.
 */
const { spawnSync } = require("child_process");
const fs = require("fs");
const path = require("path");

function resolveUip() {
  const where = spawnSync(process.platform === "win32" ? "where" : "which", ["uip"], {
    encoding: "utf8",
  });
  if (where.status === 0) return "uip";
  if (process.platform === "win32") {
    const npmUip = path.join(process.env.APPDATA || "", "npm", "uip.cmd");
    if (fs.existsSync(npmUip)) return npmUip;
  }
  return null;
}

const uip = resolveUip();
if (!uip) {
  console.error("uip not found. Run: npm run setup:cli");
  process.exit(1);
}

const args = process.argv.slice(2);
const result = spawnSync(uip, args, { stdio: "inherit", shell: process.platform === "win32" });
process.exit(result.status ?? 1);