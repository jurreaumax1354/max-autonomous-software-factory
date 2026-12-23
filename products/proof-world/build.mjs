// Resolve only the audited MAX-CORE modules, never Portal's working tree or scripts.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, writeFileSync, readFileSync } from "node:fs";
import { stripTypeScriptTypes } from "node:module";
import { join } from "node:path";

const [, , portal, out] = process.argv;
if (!portal || !out) throw Error("Usage: node build.mjs <MAX-CORE repository> <new output directory>");
const revision = "7205d487557dbe105c9640faceef37fdbd2e88aa";
const sha = bytes => createHash("sha256").update(bytes).digest("hex");
const sources = {}, files = {};
for (const module of ["world/proof", "simulation/engine", "state/value"]) {
  const path = "max-core/" + module;
  const bytes = execFileSync("git", ["-C", portal, "show", revision + ":" + path + ".ts"]);
  sources[path + ".ts"] = sha(bytes);
  files[path + ".js"] = stripTypeScriptTypes(bytes.toString(), { mode: "transform" });
}
for (const name of ["index.html", "map.css", "main.js", "world.js"]) {
  files[name] = readFileSync(new URL("./app/" + name, import.meta.url));
}
files["product.json"] = JSON.stringify({
  contract: "proof-world-reference/v1", id: "proof-world", version: "1.0.0",
  entry: "index.html", modelVersion: 1, repository: "jurreaumax1354/max-portal",
  revision, sources, node: process.version,
  inventory: Object.fromEntries(Object.entries(files).map(([name, bytes]) => [name, sha(bytes)]))
}, null, 2);
mkdirSync(out);
for (const [name, bytes] of Object.entries(files)) {
  const file = join(out, name);
  mkdirSync(join(file, ".."), { recursive: true });
  writeFileSync(file, bytes, { flag: "wx" });
}
