// Offline integration probe: Node 24, pinned Portal Git objects and a synthetic D1-shaped SQLite fixture.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { registerHooks, stripTypeScriptTypes } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";
import test from "node:test";

const [, , repo, custody] = process.argv;
const rev = "fbfe459d5741ca6438daa72f6dbee79652bea38f";
registerHooks({
  resolve(name, context, next) {
    if (name.startsWith("mii:") || (context.parentURL?.startsWith("mii:") && name.startsWith("."))) {
      return { shortCircuit: true, url: new URL(name.replace(/\.js$/, ".ts"), context.parentURL).href };
    }
    return next(name, context);
  },
  load(url, context, next) {
    if (!url.startsWith("mii:")) return next(url, context);
    const path = new URL(url).pathname.slice(1).replace(/(\/[^/.]+)$/, "$1.ts");
    let source = execFileSync("git", ["-C", repo, "show", rev + ":" + path], { encoding: "utf8" });
    // Import only the real hash function; staff JWT dependencies are outside this local test.
    if (path === "apps/worker/src/access.ts") {
      source = source.match(/export async function sha256\b[^]*?\n}/)[0];
    }
    return { shortCircuit: true, format: "module", source: path.endsWith(".json")
      ? "export default " + JSON.stringify(JSON.parse(source))
      : stripTypeScriptTypes(source, { mode: "transform" }) };
  },
});

const { MiiLifecycle } = await import("mii:/apps/worker/src/mii-lifecycle.ts");
const { executeMiiGraph } = await import("mii:/icvs/mii-execution.ts");
const job = readFileSync(join(custody, "pwa/job.json"));
assert.equal(createHash("sha256").update(job).digest("hex"),
  "44d22868078ee493b5f46eac9f6f7a262cc149f7bfe85c64f741fa622d6058e0");
const { plan } = JSON.parse(job).execution;
const graph = new Map(plan.tasks.map(t => [t.id, t.depends_on]));
graph.set(plan.web_checkpoint, []);
const run = {
  id: "synthetic-readiness", source: { facts: [] },
  target: { requirements: Array.from(graph, ([id, dependsOn]) => ({ id, dependsOn, priority: 1 })) },
};

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), "mii-"));
  const open = () => new DatabaseSync(join(dir, "probe.db"));
  let db = open();
  t.after(() => { db.close(); rmSync(dir, { recursive: true }); });
  db.exec("CREATE TABLE access_audit(id TEXT PRIMARY KEY, actor, action, resource, status);" +
    "CREATE TABLE staff_sessions(id, user_id, revoked_at, expires_at);" +
    "INSERT INTO staff_sessions VALUES ('local','A',NULL,253402300799000)");
  const DB = { prepare(sql) {
    const stmt = db.prepare(sql);
    return { bind: (...args) => ({
      run: () => ({ meta: stmt.run(...args) }),
      all: () => ({ results: stmt.all(...args) }),
      first: () => stmt.get(...args),
    }) };
  } };
  return {
    client: (id = "A") => new MiiLifecycle({ DB }, { id, sessionId: "local" }),
    restart() { db.close(); db = open(); },
    exec(sql) { db.exec(sql); },
  };
}

function verify(node, prerequisites) {
  const { id, dependsOn } = node.requirement;
  assert.deepEqual(prerequisites.map(p => p.requirementId), dependsOn);
  assert.ok(prerequisites.every(p => p.state === "passed"));
  return { requirementId: id, state: "passed", evidence: "synthetic ordering only" };
}

test("resume a failed snapshot step after reopening; preserve successful actor-scoped checkpoints", async t => {
  const f = fixture(t);
  const first = await f.client().execute(run, (node, parents) => {
    if (node.requirement.id.endsWith("/build")) throw Error("synthetic interruption");
    return verify(node, parents);
  });
  assert.equal(first.completed.get(plan.tasks.at(-1).id).state, "failed");
  f.restart();
  assert.equal((await f.client("B").checkpoints(run)).size, 0);
  assert.equal((await f.client().checkpoints({ ...run, id: "other" })).size, 0);
  const retried = [];
  const second = await f.client().execute(run, (node, parents) => {
    retried.push(node.requirement.id);
    return verify(node, parents);
  });
  assert.deepEqual(retried, plan.tasks.slice(2).map(t => t.id));
  assert.ok([...second.completed.values()].every(p => p.state === "passed"));
  f.exec("INSERT INTO access_audit SELECT 'late',actor,action,json_set(resource,'$.state','failed'),409 " +
    "FROM access_audit WHERE status=200 LIMIT 1");
  const restored = await f.client().checkpoints(run);
  assert.equal(restored.size, graph.size);
  assert.ok([...restored.values()].every(p => p.state === "passed"));
});

test("session withdrawal prevents checkpoint writes, not callback entry", async t => {
  const f = fixture(t);
  let entered = 0;
  await assert.rejects(f.client().execute(run, (node, parents) => {
    entered++;
    f.exec("UPDATE staff_sessions SET revoked_at=1");
    return verify(node, parents);
  }), /stopped before it could record/);
  assert.ok(entered > 0);
  assert.equal((await f.client().checkpoints(run)).size, 0);
});

test("failure stops scheduling and drains already running siblings", async () => {
  const entered = [];
  let drained = 0;
  await assert.rejects(executeMiiGraph(new Map(Array.from("abcde", id => [id,id])), () => [],
    async id => {
      entered.push(id);
      if (id === "a") throw Error("interrupted");
      await new Promise(resolve => setImmediate(resolve));
      drained++;
    }), /interrupted/);
  assert.deepEqual(entered, ["a","b","c","d"]);
  assert.equal(drained, 3);
});

test("MII executes a read-only Factory custody graph over accepted Web and PWA bytes", async () => {
  const { readFile } = await import("node:fs/promises");
  const nodes = new Map();
  const checked = async (file, pin) => {
    const bytes = await readFile(file);
    assert.equal(createHash("sha256").update(bytes).digest("hex"), pin);
    return bytes;
  };
  for (const [target, folder, pin] of [
    ["web", "jobs", "9c9bd800fcca562a996c465cefa1cc651cdad14cbe768b9b7cb5aa95f4a805a4"],
    ["web+pwa", "pwa", "e103d6adca6e22737538c28697253c4525c429eb5fa024778744e14d5de20c16"],
  ]) {
    const root = join(custody, folder);
    const parent = target + ":index";
    nodes.set(parent, { deps: [], run: async () => {
      const index = JSON.parse(await checked(join(root, "index.json"), pin));
      const row = index.branches[target];
      assert.equal(row.local_pass, true);
      assert.equal(row.target, target);
      return row;
    } });
    const deps = [parent];
    for (const name of ["site.zip", "manifest.json", "acceptance.json", "qualification.json", "audit.jsonl"]) {
      const id = target + ":" + name;
      nodes.set(id, { deps: [parent], run: async ([row]) => {
        const digest = name === "qualification.json" ? row.qualification_sha256 : row.evidence_sha256[name];
        await checked(join(root, row.job, name), digest);
        return digest;
      } });
      deps.push(id);
    }
    nodes.set(target, { deps, run: ([row, artifact, manifest]) => {
      assert.equal(row.artifact_sha256, artifact);
      assert.equal(row.manifest_sha256, manifest);
      return artifact;
    } });
  }
  const result = await executeMiiGraph(nodes, node => node.deps, (node, parents) => node.run(parents));
  assert.equal(result.completed.size, 14);
  assert.notEqual(result.completed.get("web"), result.completed.get("web+pwa"));
  assert.ok(result.widestBatch <= 4);
});
