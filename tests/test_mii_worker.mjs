// Real Portal scheduler and lifecycle, synthetic identities, grants and local SQLite only.
import assert from "node:assert/strict";
import { createHash, randomBytes } from "node:crypto";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";
import test from "node:test";
import { MiiLifecycle } from "./pinned_mii.mjs";
import { SyntheticMiiWorker } from "../tools/mii_worker.mjs";

const [, , , custody, assessment] = process.argv;
const hash = value => createHash("sha256").update(value).digest("hex");
const candidates = JSON.parse(readFileSync(assessment)).runs[0];
const actor = "fixture-actor";
const invocation = "fixture-invocation-web+pwa";

function fixture(t, target = "web+pwa") {
  const invocation = "fixture-invocation-" + target;
  const dir = mkdtempSync(join(tmpdir(), "worker-"));
  const path = join(dir, "fixture.sqlite");
  const binding = structuredClone(candidates[target].binding);
  const root = join(custody, target === "web" ? "jobs" : "pwa", binding.job);
  const artifact = readFileSync(join(root, "site.zip"));
  const qualification = readFileSync(join(root, "qualification.json"));
  let now = Date.now();
  const open = () => new SyntheticMiiWorker(path, MiiLifecycle, () => now);
  let host = open();
  t.after(() => { host.close(); rmSync(dir, { recursive: true }); });
  const scope = { actor, invocation, binding, execution: "fixture-execution-" + target, grant: "fixture-grant-" + target,
    allowed: true, session: "fixture-session-" + target, expires: now + 60000 };
  host.provision(scope);
  const entered = [];
  const workers = {};
  const values = { artifact, qualification, reconcile: JSON.stringify(binding) };
  for (const [task, data] of Object.entries(values)) {
    const credential = randomBytes(32).toString("hex");
    const ticket = host.assign(invocation, { assignment: target + "-a-" + task, worker: "w-" + task,
      task, credential, expires: now + 30000 });
    workers[task] = { ticket, credential, enter: async ({ guard }) => {
      entered.push(task);
      guard();
      return { credential, value: hash(data) };
    } };
  }
  return {
    get host() { return host; }, scope, binding, artifact, qualification, workers, entered,
    restart() { host.close(); host = open(); },
    advance(ms) { now += ms; },
    execute: () => host.execute(invocation, binding, workers),
    accept: () => host.accept(invocation, binding, artifact, qualification),
    stop: reason => host.stop(invocation, reason),
    sql(query) {
      const db = new DatabaseSync(path);
      try { db.exec(query); } finally { db.close(); }
    },
  };
}

for (const target of ["web", "web+pwa"]) {
  test(target + " read-only evidence review, restart and terminal replay rejection", async t => {
    const f = fixture(t, target);
    const { invocation } = f.scope;
    const result = await f.execute();
    assert.equal(result.completed.size, 3);
    assert.equal(f.entered.at(-1), "reconcile");
    const accepted = f.accept();
    f.restart();
    f.advance(70000);
    assert.deepEqual(f.host.recover(actor, invocation, accepted.checkpoint), accepted.receipt);
    assert.throws(() => f.host.recover("other", invocation, accepted.checkpoint));
    assert.throws(() => f.host.recover(actor, invocation, "0".repeat(64)));
    assert.throws(f.accept);
    assert.equal(f.stop("CANCEL_PENDING"), "ACCEPTED");
    await assert.rejects(f.execute());
    assert.equal(f.entered.length, 3);
    console.log(JSON.stringify(accepted));
  });
}

for (const reason of ["WITHDRAWN", "REVOKED", "CANCEL_PENDING"]) {
  test(reason + " before entry survives restart", async t => {
    const f = fixture(t);
    f.stop(reason);
    f.restart();
    await assert.rejects(f.execute());
    assert.deepEqual(f.entered, []);
    assert.throws(f.accept);
  });
}

for (const key of ["actor", "invocation", "execution", "grant", "task", "worker", "assignment", "generation"]) {
  test("ticket binding: " + key, async t => {
    const f = fixture(t);
    for (const w of Object.values(f.workers)) w.ticket[key] = "other";
    await assert.rejects(f.execute());
    assert.deepEqual(f.entered, []);
  });
}

test("wrong worker capability never enters", async t => {
  const f = fixture(t);
  for (const w of Object.values(f.workers)) w.credential = "0".repeat(64);
  await assert.rejects(f.execute());
  assert.deepEqual(f.entered, []);
});

test("result must authenticate independently", async t => {
  const f = fixture(t);
  f.workers.artifact.enter = () => ({ credential: f.workers.qualification.credential, value: hash(f.artifact) });
  await assert.rejects(f.execute());
  assert.ok(!f.entered.includes("reconcile"));
  assert.throws(f.accept);
});

test("reject replay of grant or assignment", t => {
  const f = fixture(t);
  assert.throws(() => f.host.provision({ ...f.scope, invocation: "other", session: "other", execution: "other" }));
  assert.throws(() => f.host.assign(invocation, { assignment: "second", task: "artifact", worker: "other",
    credential: "a".repeat(64), expires: f.scope.expires }));
});

test("expired authority and no restart resumption", async t => {
  const f = fixture(t);
  f.advance(60000);
  f.restart();
  await assert.rejects(f.execute());
  assert.deepEqual(f.entered, []);
});

test("denied grant cannot create a new execution", async t => {
  const f = fixture(t);
  assert.throws(() => f.host.provision({ ...f.scope, invocation: "other", execution: "other",
    grant: "other", session: "other", allowed: false }), /invalid worker scope/);
  await assert.rejects(f.host.execute("other", f.binding, f.workers), /unknown invocation/);
  assert.deepEqual(f.entered, []);
});

test("renewed leases allow recovery with no duplicate callback", async t => {
  const f = fixture(t);
  for (const w of Object.values(f.workers)) {
    w.ticket = f.host.renew(w.ticket, w.credential, f.scope.expires);
  }
  f.advance(31000);
  await f.execute();
  f.restart();
  await f.execute();
  assert.equal(f.entered.length, 3);
  assert.equal(f.accept().receipt.synthetic, true);
});

test("worker result after expiry cannot authorize dependent work", async t => {
  const f = fixture(t);
  f.workers.artifact.enter = async () => {
    await Promise.resolve();
    f.advance(31000);
    return { credential: f.workers.artifact.credential, value: hash(f.artifact) };
  };
  await assert.rejects(f.execute());
  assert.ok(!f.entered.includes("reconcile"));
  assert.throws(f.accept);
});

test("lease expires before grant", async t => {
  const f = fixture(t);
  f.advance(30000);
  await assert.rejects(f.execute());
  assert.deepEqual(f.entered, []);
});

test("renewal rotates generation and refuses old ticket", async t => {
  const f = fixture(t);
  for (const w of Object.values(f.workers)) {
    const updated = f.host.renew(w.ticket, w.credential, f.scope.expires);
    assert.equal(updated.generation, 2);
    assert.throws(() => f.host.renew(w.ticket, w.credential, f.scope.expires));
  }
  await assert.rejects(f.execute());
  assert.deepEqual(f.entered, []);
});

for (const reason of ["WITHDRAWN", "CANCEL_PENDING"]) {
  test(reason + " during non-interruptible callback", async t => {
    const f = fixture(t);
    const started = Promise.withResolvers();
    const finish = Promise.withResolvers();
    f.workers.artifact.enter = async controls => {
      started.resolve(controls);
      await finish.promise;
      return { credential: f.workers.artifact.credential, value: hash(f.artifact) };
    };
    const running = f.execute();
    const controls = await started.promise;
    assert.equal(f.stop(reason), reason);
    assert.equal(controls.signal.aborted, true);
    assert.throws(controls.guard);
    assert.throws(() => f.host.close());
    finish.resolve();
    await assert.rejects(running);
    f.restart();
    assert.equal(f.host.status(invocation), reason === "WITHDRAWN" ? reason : "CANCELLED");
    await assert.rejects(f.execute());
    assert.throws(f.accept);
  });
}

test("interrupted worker cannot acknowledge by restart", async t => {
  const f = fixture(t);
  f.sql("UPDATE assignments SET state='RUNNING' WHERE task='artifact'");
  f.stop("CANCEL_PENDING");
  f.restart();
  assert.equal(f.host.status(invocation), "CANCEL_PENDING");
  await assert.rejects(f.execute());
  assert.deepEqual(f.entered, []);
});

test("duplicate journal proof rejected at acceptance", async t => {
  const f = fixture(t);
  await f.execute();
  f.sql("INSERT INTO access_audit SELECT 'replay',actor,action,resource,status FROM access_audit LIMIT 1");
  f.restart();
  await assert.rejects(f.execute(), /duplicate/);
  assert.throws(f.accept, /duplicate/);
});

test("changed terminal checkpoint blocks recovery", async t => {
  const f = fixture(t);
  await f.execute();
  const result = f.accept();
  f.sql("UPDATE access_audit SET resource=json_set(resource,'$.evidence','changed')");
  f.restart();
  assert.throws(() => f.host.recover(actor, invocation, result.checkpoint));
});

test("source or artifact substitution cannot obtain acceptance", async t => {
  const f = fixture(t);
  await f.execute();
  assert.throws(() => f.host.accept(invocation, f.binding, Buffer.from("changed"), f.qualification));
  f.binding.source = "0".repeat(64);
  assert.throws(f.accept);
});

test("withdrawal after checkpoint prevents conditional commit", async t => {
  const f = fixture(t);
  await f.execute();
  f.stop("WITHDRAWN");
  assert.throws(f.accept);
});

test("interrupted receipt transaction leaves no accepted state", async t => {
  const f = fixture(t);
  await f.execute();
  f.sql("CREATE TRIGGER interrupt BEFORE UPDATE OF receipt ON runs BEGIN SELECT RAISE(ABORT,'interrupted'); END");
  assert.throws(f.accept, /interrupted/);
  f.restart();
  assert.equal(f.host.status(invocation), "OPEN");
  assert.throws(() => f.host.recover(actor, invocation, "0".repeat(64)));
  f.stop("REVOKED");
  assert.throws(f.accept);
});

test("failed worker blocks dependent but drains independent worker", async t => {
  const f = fixture(t);
  f.workers.artifact.enter = () => { throw Error("failed"); };
  await assert.rejects(f.execute());
  assert.deepEqual(f.entered, ["qualification"]);
  assert.throws(f.accept);
});
