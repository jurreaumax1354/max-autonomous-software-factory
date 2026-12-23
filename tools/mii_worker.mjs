/** Local-only worker boundary for read-only Factory evidence checks.
 * The coordinator, database and injected MII implementation are trusted.
 * Workers get a scoped ticket and guard, never database or control access.
 */
import { createHash } from "node:crypto";
import { DatabaseSync } from "node:sqlite";

const hash = value => createHash("sha256").update(value).digest("hex");
const digest = object => hash(JSON.stringify(object));
const id = value => typeof value === "string" && /^[a-zA-Z0-9._:+/-]{1,256}$/.test(value);
const pin = value => typeof value === "string" && /^[a-f0-9]{64}$/.test(value);
const tasks = ["artifact", "qualification", "reconcile"];
const dependencies = task => task === "reconcile" ? tasks.slice(0, 2) : [];
function requireScope(valid, message = "invalid worker scope") {
  if (!valid) throw Error(message);
}

// The adapter consumes a trusted reconciliation, not a worker's self-declared scope.
function scopeOf(binding) {
  const b = structuredClone(binding);
  requireScope([b.product, b.version, b.target, b.job, b.recipe, b.transaction].every(id));
  requireScope([b.source, b.intake, b.plan, b.production_plan, b.recipe_sha256, b.adapter_sha256,
    b.artifact_sha256, b.qualification_sha256, b.acceptance_sha256, b.eligibility_sha256,
    b.manifest_sha256, b.audit_sha256].every(pin));
  return b;
}

export class SyntheticMiiWorker {
  #db;
  #lifecycle;
  #clock;
  #active = new Map();

  constructor(path, MiiLifecycle, clock = Date.now) {
    const db = this.#db = new DatabaseSync(path);
    this.#clock = clock;
    db.exec(`
      PRAGMA synchronous=FULL;
      CREATE TABLE IF NOT EXISTS staff_sessions(id TEXT PRIMARY KEY,user_id,revoked_at,expires_at);
      CREATE TABLE IF NOT EXISTS access_audit(id TEXT PRIMARY KEY,actor,action,resource,status);
      CREATE TABLE IF NOT EXISTS runs(
        invocation TEXT PRIMARY KEY,actor,session,execution UNIQUE,scope,grant_id UNIQUE,
        issued,expires,state,receipt);
      CREATE TABLE IF NOT EXISTS assignments(
        assignment TEXT PRIMARY KEY,invocation,task,worker,credential UNIQUE,
        issued,expires,generation,state,proof,UNIQUE(invocation,task));`);
    // Minimal local D1 surface for the actual Portal lifecycle checkpoint statements.
    const DB = { prepare(sql) {
      const stmt = db.prepare(sql);
      return { bind: (...args) => ({
        run: () => ({ meta: stmt.run(...args) }),
        all: () => ({ results: stmt.all(...args) }),
        first: () => stmt.get(...args),
      }) };
    } };
    this.#lifecycle = run => new MiiLifecycle({ DB }, { id: run.actor, sessionId: run.session });
  }

  close() {
    requireScope(!this.#active.size, "callbacks still running");
    this.#db.close();
  }

  #atomic(fn) {
    this.#db.exec("BEGIN IMMEDIATE");
    try {
      const result = fn();
      this.#db.exec("COMMIT");
      return result;
    } catch (error) {
      this.#db.exec("ROLLBACK");
      throw error;
    }
  }

  // Synthetic setup only. A historical Gate A receipt is never a grant.
  provision({ actor, session, invocation, execution, grant, binding, expires, allowed }) {
    const now = this.#clock();
    requireScope(allowed === true && [actor, session, invocation, execution, grant].every(id)
      && Number.isSafeInteger(expires) && expires > now);
    const scope = JSON.stringify(scopeOf(binding));
    this.#atomic(() => {
      this.#db.prepare("INSERT INTO staff_sessions VALUES(?,?,NULL,?)").run(session, actor, expires);
      this.#db.prepare("INSERT INTO runs VALUES(?,?,?,?,?,?,?,?,'OPEN',NULL)")
        .run(invocation, actor, session, execution, scope, grant, now, expires);
    });
  }

  #run(invocation) {
    const run = this.#db.prepare("SELECT * FROM runs WHERE invocation=?").get(invocation);
    requireScope(run, "unknown invocation");
    return run;
  }

  #live(run) {
    const session = this.#db.prepare("SELECT * FROM staff_sessions WHERE id=? AND user_id=?")
      .get(run.session, run.actor);
    const now = this.#clock();
    requireScope(run.state === "OPEN" && session && session.revoked_at === null &&
      now >= run.issued && now < run.expires && now < session.expires_at, "inactive authority");
  }

  assign(invocation, { task, worker, assignment, credential, expires }) {
    return this.#atomic(() => {
      const run = this.#run(invocation);
      this.#live(run);
      const now = this.#clock();
      requireScope(tasks.includes(task) && id(worker) && id(assignment) && pin(credential)
        && Number.isSafeInteger(expires) && expires > now && expires <= run.expires);
      this.#db.prepare("INSERT INTO assignments VALUES(?,?,?,?,?,?,?,1,'READY',NULL)")
        .run(assignment, invocation, task, worker, hash(credential), now, expires);
      return { actor: run.actor, invocation, execution: run.execution, grant: run.grant_id,
        assignment, worker, task, generation: 1 };
    });
  }

  #lease(run, task) {
    this.#live(run);
    const row = this.#db.prepare("SELECT * FROM assignments WHERE invocation=? AND task=?")
      .get(run.invocation, task);
    const now = this.#clock();
    requireScope(row && now >= row.issued && now < row.expires && row.expires <= run.expires,
      "missing or expired lease");
    return row;
  }

  #authenticate(run, task, ticket, credential, state) {
    const row = this.#lease(run, task);
    requireScope(row.state === state && ticket?.actor === run.actor && ticket.invocation === run.invocation
      && ticket.execution === run.execution && ticket.grant === run.grant_id && ticket.task === task
      && ticket.assignment === row.assignment && ticket.worker === row.worker
      && ticket.generation === row.generation && pin(credential) && hash(credential) === row.credential,
    "stale or unmatched assignment");
    return row;
  }

  renew(ticket, credential, expires) {
    return this.#atomic(() => {
      const run = this.#run(ticket.invocation);
      const row = this.#authenticate(run, ticket.task, ticket, credential, "READY");
      requireScope(Number.isSafeInteger(expires) && expires > row.expires && expires <= run.expires);
      this.#db.prepare("UPDATE assignments SET expires=?,generation=generation+1 WHERE assignment=?")
        .run(expires, row.assignment);
      return { ...ticket, generation: row.generation + 1 };
    });
  }

  status(invocation) {
    return this.#run(invocation).state;
  }

  #ack(invocation) {
    this.#db.prepare(`UPDATE runs SET state='CANCELLED' WHERE invocation=? AND state='CANCEL_PENDING'
      AND NOT EXISTS(SELECT 1 FROM assignments WHERE invocation=? AND state='RUNNING')`)
      .run(invocation, invocation);
  }

  stop(invocation, reason) {
    requireScope(["CANCEL_PENDING", "REVOKED", "WITHDRAWN"].includes(reason));
    this.#atomic(() => {
      const run = this.#run(invocation);
      if (run.state !== "OPEN") return;
      this.#db.prepare("UPDATE runs SET state=? WHERE invocation=?").run(reason, invocation);
      this.#db.prepare("UPDATE staff_sessions SET revoked_at=? WHERE id=?")
        .run(this.#clock(), run.session);
      this.#ack(invocation);
    });
    for (const active of this.#active.values()) {
      if (active.invocation === invocation) active.controller.abort();
    }
    return this.status(invocation);
  }

  #proof(run, row) {
    const scope = JSON.parse(run.scope);
    const value = row.task === "reconcile" ? digest(scope) : scope[row.task + "_sha256"];
    return digest([run.actor, run.session, run.invocation, run.execution, run.grant_id, run.expires,
      digest(scope), row.task, row.assignment, row.worker, row.generation, row.expires, value]);
  }

  #verify(run, task, checkpoint) {
    const row = this.#db.prepare("SELECT * FROM assignments WHERE invocation=? AND task=?")
      .get(run.invocation, task);
    requireScope(row?.state === "DONE" && checkpoint?.state === "passed"
      && checkpoint.requirementId === task && checkpoint.evidence === row.proof
      && row.proof === this.#proof(run, row), "checkpoint mismatch");
  }

  #snapshot(run) {
    return { id: digest([run.actor, run.invocation, run.execution]), source: { facts: [] },
      target: { requirements: tasks.map(task => ({ id: task, dependsOn: dependencies(task), priority: 1 })) } };
  }

  async execute(invocation, binding, workers) {
    const run = this.#run(invocation);
    this.#live(run);
    requireScope(run.scope === JSON.stringify(scopeOf(binding)));
    const lifecycle = this.#lifecycle(run);
    const snapshot = this.#snapshot(run);
    const saved = await lifecycle.checkpoints(snapshot);
    for (const [task, checkpoint] of saved) {
      this.#verify(run, task, checkpoint);
      this.#journalProof(run, task);
    }
    const result = await lifecycle.execute(snapshot, async (node, parents) => {
      const task = node.requirement.id;
      const { ticket, credential, enter } = workers[task];
      const controller = new AbortController();
      const check = () => this.#authenticate(this.#run(invocation), task, ticket, credential, "RUNNING");
      const assignment = this.#atomic(() => {
        const row = this.#authenticate(this.#run(invocation), task, ticket, credential, "READY");
        dependencies(task).forEach((id, i) => this.#verify(run, id, parents[i]));
        this.#db.prepare("UPDATE assignments SET state='RUNNING' WHERE assignment=?").run(row.assignment);
        return row.assignment;
      });
      this.#active.set(assignment, { invocation, controller });
      try {
        // No await between the final check and entry. Other SQLite writers are excluded.
        const pending = this.#atomic(() => {
          check();
          return enter({ signal: controller.signal, guard: () => { check(); } });
        });
        const response = await pending;
        const value = response.value;
        const proof = this.#atomic(() => {
          const row = this.#authenticate(this.#run(invocation), task, ticket, response.credential, "RUNNING");
          const scope = JSON.parse(run.scope);
          requireScope(value === (task === "reconcile" ? digest(scope) : scope[task + "_sha256"]));
          const evidence = this.#proof(run, row);
          this.#db.prepare("UPDATE assignments SET state='DONE', proof=? WHERE assignment=?")
            .run(evidence, assignment);
          return evidence;
        });
        return { requirementId: task, state: "passed", gap: "SATISFIED", disposition: "executed",
          observedAt: new Date(this.#clock()).toISOString(), evidence: proof };
      } finally {
        this.#active.delete(assignment);
        this.#atomic(() => {
          this.#db.prepare("UPDATE assignments SET state='STOPPED' WHERE assignment=? AND state='RUNNING'")
            .run(assignment);
          this.#ack(invocation);
        });
      }
    });
    const current = this.#run(invocation);
    this.#live(current);
    for (const task of tasks) this.#verify(current, task, result.completed.get(task));
    this.#terminal(current);
    return result;
  }

  #journalProof(run, task) {
    const snapshot = this.#snapshot(run);
    // Require exactly one original checkpoint. Even an identical replay is ambiguous.
    const rows = this.#db.prepare(`SELECT resource,status FROM access_audit
      WHERE actor=? AND action=? AND json_extract(resource,'$.requirementId')=?`)
      .all(run.actor, "mii.snapshots.v1.step:" + snapshot.id, task);
    requireScope(rows.length === 1 && rows[0].status === 200, "missing or duplicate checkpoint");
    const checkpoint = JSON.parse(rows[0].resource);
    this.#verify(run, task, checkpoint);
    return checkpoint.evidence;
  }

  #terminal(run) {
    return Object.fromEntries(tasks.map(task => [task, this.#journalProof(run, task)]));
  }

  #receipt(run, at) {
    const scope = JSON.parse(run.scope);
    return { contract: "synthetic-worker-review/v1", synthetic: true, operational: false,
      distribution: false, actor: run.actor, invocation: run.invocation, execution: run.execution,
      session: run.session, grant: run.grant_id, issued: run.issued, expires: run.expires,
      accepted: at, binding: scope, checkpoints: this.#terminal(run) };
  }

  accept(invocation, binding, archive, qualification) {
    return this.#atomic(() => {
      const run = this.#run(invocation);
      this.#live(run);
      const scope = scopeOf(binding);
      requireScope(run.scope === JSON.stringify(scope) && hash(archive) === scope.artifact_sha256 &&
        hash(qualification) === scope.qualification_sha256, "acceptance input changed");
      const receipt = this.#receipt(run, this.#clock());
      for (const task of tasks) this.#lease(run, task);
      const raw = JSON.stringify(receipt);
      const saved = this.#db.prepare(`UPDATE runs SET state='ACCEPTED',receipt=?
        WHERE invocation=? AND state='OPEN' AND receipt IS NULL AND expires>?`)
        .run(raw, invocation, this.#clock());
      requireScope(saved.changes === 1, "conditional commit refused");
      return { receipt, checkpoint: hash(raw) };
    });
  }

  recover(actor, invocation, checkpoint) {
    return this.#atomic(() => {
      const run = this.#run(invocation);
      requireScope(run.actor === actor && run.state === "ACCEPTED" && hash(run.receipt) === checkpoint,
        "no matching terminal result");
      const original = JSON.parse(run.receipt);
      requireScope(JSON.stringify(this.#receipt(run, original.accepted)) === run.receipt,
        "inconsistent terminal history");
      return original;
    });
  }
}
