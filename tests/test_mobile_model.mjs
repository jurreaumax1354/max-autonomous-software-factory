// Compare the actual mobile runtime to the original, pinned ES-module model.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";
import { runInNewContext } from "node:vm";
import { pathToFileURL } from "node:url";

const [, , source, asset] = process.argv;
const { start, step, cells, guideResponse } = await import(pathToFileURL(join(source, "world.js")));
const code = readFileSync(asset, "utf8");
function launch() {
  const context = {};
  runInNewContext(code, context, { timeout: 1000 });
  return (action, save = "", now = 0) => JSON.parse(context.proofWorld(action, save, now));
}

test("mobile state, projection and guide match MAX-CORE after each action", () => {
  const play = launch();
  let saved = "";
  let state = start("proof-world.local", "Crossroads", "Explorer", 0);
  for (const action of ["open", "west", "west", "east", "south", "south", "east", "east",
                        "south", "south", "east", "east", "east", "help", "greet", "advance"]) {
    const result = play(action, saved);
    saved = result.save;
    if (action !== "open") state = step(state, action, 0);
    assert.deepEqual(JSON.parse(saved).state, state);
    assert.deepEqual(result.cells, cells(state.world));
    assert.equal(result.reply, guideResponse(state.world));
    assert.equal(result.event, state.world.events.at(-1));
    assert.equal(result.reputation, state.world.resident.reputation);
  }
  assert.equal(state.world.resident.reputation, 3);
  assert.equal(state.world.hour, 9);
});

test("independent session restores state; elapsed simulation capped at 168 hours", () => {
  const play = launch();
  const saved = play("help", play("open").save);
  const reopen = launch();
  assert.deepEqual(reopen("open", saved.save), saved);
  const later = reopen("enter", saved.save, 720000000);
  assert.equal(later.hour, 176);
  assert.equal(later.reputation, 2);
  assert.throws(() => reopen("advance", later.save, 0));
});

test("reject incompatible save, corrupt positions, missing world and unsupported action", () => {
  const play = launch();
  const { save } = play("open");
  assert.throws(() => play("enable-agent", save));
  assert.throws(() => play("help"));
  assert.throws(() => play("open", "{}"));
  const data = JSON.parse(save);
  data.state.world.player.position = { x: 3, y: 3 };
  assert.throws(() => play("open", JSON.stringify(data)));
});
