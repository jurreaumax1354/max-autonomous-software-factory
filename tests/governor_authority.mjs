// Offline cross-check: actual Portal functions and schema, synthetic rows only.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { registerHooks } from "node:module";
import { DatabaseSync } from "node:sqlite";
import test from "node:test";

const worker = new URL("../../max-portal/apps/worker/", import.meta.url);
// Load the Worker's TS sources without a bundle. JWT handling is out of scope:
// fail loudly if this SQL test ever tries to verify a token.
const loader = registerHooks({
  resolve(name, context, next) {
    if (context.parentURL?.startsWith(worker.href) && name.startsWith("./")) {
      if (name === "./staff-jwt.js") {
        return { shortCircuit: true, url: "data:text/javascript,export function verifyStaffJwt(){throw Error('JWT verification not available')}" };
      }
      if (name.endsWith(".js")) return next(name.slice(0, -3) + ".ts", context);
    }
    return next(name, context);
  },
});
const { factoryGrant, factoryAuthorized, factoryFence } =
  await import(new URL("src/factory-authority.ts", worker));
const { staffIdentity } = await import(new URL("src/access.ts", worker));
loader.deregister();

function fixture(t) {
  const db = new DatabaseSync(":memory:");
  t.after(() => db.close());
  for (const schema of ["0022_security_audit", "0028_staff_sessions"]) {
    db.exec(readFileSync(new URL("d1/migrations/" + schema + ".sql", worker), "utf8"));
  }
  db.exec("CREATE TABLE products(id TEXT PRIMARY KEY, writes INTEGER DEFAULT 0); INSERT INTO products(id) VALUES ('one'), ('two')");
  const env = {
    ENVIRONMENT: "nonproduction",
    STAFF_CREDENTIALS: JSON.stringify([{ id: "fixture", role: "Governor", tokenSha256: "0".repeat(64) }]),
    DB: {
      prepare(sql) {
        const statement = db.prepare(sql);
        return { bind: (...values) => ({
          run: () => statement.run(...values),
          all: () => ({ results: statement.all(...values) }),
        }) };
      },
    },
  };
  const now = Date.now();
  for (const id of ["origin", "review", "expired", "operator"]) {
    db.prepare("INSERT INTO staff_sessions(id,user_id,role,created_at,expires_at) VALUES (?,?,?,?,?)")
      .run(id, "fixture", id === "operator" ? "Operator" : "Governor", now - 2000,
           id === "expired" ? now - 1000 : now + 60000);
  }
  return {
    db, env,
    grant: (id, decision = false, actor = "fixture") =>
      factoryGrant(env.DB, "one", actor, id, decision).run().changes,
    write: (product = "one") => db.prepare(
      "UPDATE products SET writes=writes+1 WHERE id=? AND " + factoryFence(env, "products.id")
    ).run(product).changes,
  };
}

test("no caller, missing session, wrong user, wrong role or expired session cannot authorize", async t => {
  const { env, grant, write } = fixture(t);
  assert.equal(await staffIdentity(new Request("https://fixture.invalid"), env), null);
  assert.equal(grant(undefined), 0);
  for (const id of ["unknown", "expired", "operator"]) {
    assert.throws(() => grant(id), /NOT NULL constraint failed: security_audit.event_type/);
  }
  assert.throws(() => grant("origin", false, "other"), /NOT NULL constraint failed/);
  assert.equal(grant("review", true), 1);
  assert.equal(await factoryAuthorized(env, "one"), false);
  assert.equal(write(), 0);
});

test("product grant retains first issuer session and requires configured staff on read", async t => {
  const { env, grant, write, db } = fixture(t);
  assert.equal(grant("origin"), 1);
  assert.equal(grant("review"), 0);
  assert.equal(db.prepare("SELECT details FROM security_audit WHERE id='factory-grant-one'").get().details,
               JSON.stringify({sessionId: "origin"}));
  assert.equal(await factoryAuthorized(env, "one"), true);
  assert.equal(write(), 1);
  assert.equal(await factoryAuthorized(env, "two"), false);
  assert.equal(write("two"), 0);
  env.STAFF_CREDENTIALS = "[]";
  assert.equal(await factoryAuthorized(env, "one"), false);
});

for (const session of ["origin", "review"]) {
  test("withdrawal of " + session + " between precheck and write fences the write", async t => {
    const { db, env, grant, write } = fixture(t);
    grant("origin");
    grant("review", true);
    assert.equal(await factoryAuthorized(env, "one"), true);
    db.prepare("INSERT INTO staff_revocations VALUES (?,?,?,?,?,?,?,?)")
      .run("withdraw", session, session, "fixture", 0, "once", "trace", Date.now());
    assert.equal(write(), 0);
    assert.equal(await factoryAuthorized(env, "one"), false);
    assert.equal(db.prepare("SELECT json_extract(details,'$.correlationId') AS ref FROM security_audit WHERE event_type='staff_session_revoked'").get().ref, "trace");
  });
}
