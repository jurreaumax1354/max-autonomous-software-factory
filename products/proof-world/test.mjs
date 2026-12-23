// Synthetic inputs to the actual extracted product, no network or Portal service.
import test from "node:test";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { join } from "node:path";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";

const root = process.argv[2];
const load = file => import(pathToFileURL(join(root, file)));
const { start, step, save, restore, cells, slot, guideResponse } = await load("world.js");
const { gridPhysics } = await load("max-core/world/proof.js");
const initial = start("synthetic", "World", "Explorer", 0);
const play = actions => actions.reduce((s, a) => step(s, a, 0), initial);

test("compiled module inventory and entry", () => {
  const product = JSON.parse(readFileSync(join(root, "product.json")));
  assert.ok(product.inventory[product.entry]);
  for (const [file, expected] of Object.entries(product.inventory))
    assert.equal(createHash("sha256").update(readFileSync(join(root, file))).digest("hex"), expected);
});

test("movement, edge, obstacle and immutability", () => {
  const before = structuredClone(initial);
  const edge = play(["west", "west"]);
  assert.deepEqual(edge.world.player.position, { x: 0, y: 1 });
  assert.deepEqual(edge.world.player.velocity, { x: 0, y: 0 });
  const hit = play(["south", "south", "east", "east"]);
  assert.deepEqual(hit.world.player.position, { x: 2, y: 3 });
  assert.equal(hit.world.events.at(-1), "Movement blocked");
  assert.deepEqual(initial, before);
});

test("invalid actions and invalid model state rejected", () => {
  for (const action of ["enable-agent", "jump", null, "outside"])
    assert.throws(() => step(initial, action, 0));
  assert.throws(() => gridPhysics.tick({ x: 1, y: 1 }, { x: 1, y: 1 }, 1), RangeError);
  assert.throws(() => gridPhysics.tick({ x: 1, y: 1 }, { x: 1, y: 0 }, 2), RangeError);
  const invalid = structuredClone(initial);
  invalid.world.player.position = { x: 3, y: 3 };
  assert.throws(() => step(invalid, "advance", 0));
});

test("model replay, guide memory and bounded host catch-up", () => {
  const actions = ["advance", "north", "help"];
  const s = play(actions);
  assert.equal(s.world.hour, 9);
  assert.match(guideResponse(s.world), /remember your help/);
  assert.deepEqual(s, play(actions));
  assert.equal(step(s, "enter", 3599999), s);
  const later = step(s, "enter", 200 * 3600000);
  assert.equal(later.world.hour, 177);
  assert.equal(later.world.events.length, 12);
  assert.throws(() => step(later, "enter", 1));
});

test("render projection preserves overlap and obstacle", () => {
  const map = cells(play([...Array(4).fill("east"), ...Array(4).fill("south")]).world);
  assert.equal(map.length, 49);
  assert.ok(map[40].player && map[40].guide);
  assert.ok(map[24].obstacle);
});

function memory() {
  const data = new Map();
  return { getItem: k => data.get(k) ?? null, setItem: (k, v) => data.set(k, v) };
}

test("restore, corruption, version and stale writer", async () => {
  const store = memory();
  const first = await save(store, null, initial);
  const second = await save(store, first, play(["greet"]));
  assert.deepEqual(await restore(second), play(["greet"]));
  await assert.rejects(save(store, first, play(["advance"])), /another tab/);
  await assert.rejects(restore(second.replace("Explorer", "Other")), /Damaged/);
  await assert.rejects(restore(second.replace(slot, "future")), /incompatible/);
  await assert.rejects(restore(second.slice(0, -2)));
  assert.deepEqual(await restore(store.getItem(slot + ".previous")), initial);
});

test("interrupted primary write retains exact last committed snapshot", async () => {
  const store = memory();
  const first = await save(store, null, initial);
  const write = store.setItem;
  store.setItem = (k,v) => {
    if (k === slot) throw Error("interrupted");
    write(k,v);
  };
  await assert.rejects(save(store, first, play(["help"])), /interrupted/);
  assert.equal(store.getItem(slot), first);
  assert.deepEqual(await restore(store.getItem(slot)), initial);
});
