// Read-only contract tests against Portal Git objects. No service, grant or signing key.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { registerHooks, stripTypeScriptTypes } from "node:module";
import { join } from "node:path";
import test from "node:test";

const [, , repo, custody] = process.argv;
const revision = "7205d487557dbe105c9640faceef37fdbd2e88aa";
const hash = data => createHash("sha256").update(data).digest("hex");
registerHooks({
  resolve(name, context, next) {
    if (name.startsWith("sim:") || context.parentURL?.startsWith("sim:")) {
      return { shortCircuit: true, url: new URL(name.replace(/\.js$/, ".ts"), context.parentURL).href };
    }
    return next(name, context);
  },
  load(url, context, next) {
    if (!url.startsWith("sim:")) return next(url, context);
    const path = new URL(url).pathname.slice(1);
    const source = execFileSync("git", ["-C", repo, "show", revision + ":" + path], { encoding: "utf8" });
    return { shortCircuit: true, format: "module", source: stripTypeScriptTypes(source, { mode: "transform" }) };
  },
});
const { simulateDistribution } = await import("sim:/apps/worker/src/max-sim-distribution.ts");

for (const [target, folder, pin] of [
  ["web", "jobs", "9c9bd800fcca562a996c465cefa1cc651cdad14cbe768b9b7cb5aa95f4a805a4"],
  ["web+pwa", "pwa", "e103d6adca6e22737538c28697253c4525c429eb5fa024778744e14d5de20c16"],
]) {
  const read = path => readFileSync(join(custody, folder, path));
  const index = read("index.json");
  assert.equal(hash(index), pin);
  const branch = JSON.parse(index).branches[target];
  const original = read(branch.manifest).toString("utf8");
  assert.equal(hash(original), branch.manifest_sha256);
  const { job, product, version, sha256 } = JSON.parse(original);
  const zip = read(join(job, "site.zip"));
  assert.equal(hash(zip), branch.artifact_sha256);
  assert.equal(hash(zip), sha256["site.zip"]);

  // Synthetic transport envelope. Only the original case tests the unmodified destination.
  async function rejected(platform, manifest, error, digest = hash(manifest)) {
    const scope = {
      job_id: job, product_id: product, release_candidate: version, platform,
      build_id: hash(zip), package_sha256: hash(zip), profile_version: "1", destination: "max-sim:test",
    };
    const request = {
      scope, manifest, manifest_sha256: digest, challenge: "a".repeat(48),
      factory_id: "synthetic", artifact_name: "site.zip", files: { "site.zip": zip.toString("base64") },
    };
    const binding = {
      factoryId: request.factory_id, issuer: "fixture", policy: "synthetic",
      destination: scope.destination, targets: [platform], profileVersion: scope.profile_version,
    };
    const authority = { authorize() { assert.fail("must reject before authorization"); } };
    await assert.rejects(simulateDistribution(request, binding, authority, "accept", new Date(0)), error);
  }

  const mismatch = /manifest does not match release scope/;
  test(target + ": original deployment rejected", () =>
    rejected(target, original, target === "web" ? mismatch : /invalid distribution scope/));

  const probe = target.replace("+", "-");
  if (probe !== target) {
    test(target + ": synthetic alias cannot fix the manifest", () => rejected(probe, original, mismatch));
  }
  test(target + ": stale manifest digest rejected", () =>
    rejected(probe, original + " ", /missing or invalid manifest/, hash(original)));
  test(target + ": synthetic six-field envelope still lacks simulation inputs", () =>
    rejected(probe, JSON.stringify({ job, project: product, scaffold: "synthetic", sha256,
      target: probe, version }), /incomplete distribution package/));
}
