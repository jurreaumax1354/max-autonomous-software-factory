import { createProofWorld, applyWorldAction, worldSimulation } from "./max-core/world/proof.js";
export { guideResponse } from "./max-core/world/proof.js";

export const slot = "max.proof-world.v1";
const moves = ["north", "west", "south", "east"];
const natural = n => Number.isSafeInteger(n) && n >= 0;
const name = v => typeof v === "string" && v.trim() && v.length <= 60 && !/[\x00-\x1f\x7f]/.test(v);

function validate({ world: w, version, updated }) {
  const { x, y } = w.player.position;
  const v = w.player.velocity, r = w.resident;
  if (!natural(version) || !natural(updated) || w.modelVersion !== 1 ||
      !name(w.id) || !name(w.name) || !name(w.player.name) || !natural(w.hour) || w.hour < 8 ||
      !natural(x) || !natural(y) || x > 6 || y > 6 || (x === 3 && y === 3) ||
      !Number.isInteger(v.x) || !Number.isInteger(v.y) || Math.abs(v.x) + Math.abs(v.y) > 1 ||
      r.name !== "Guide" || r.position.x !== 5 || r.position.y !== 5 || r.agentEnabled !== undefined ||
      !natural(r.visits) || !natural(r.reputation) || r.reputation > 100 ||
      !(r.visits ? ["greet", "help"].includes(r.lastInteraction) : r.lastInteraction === null) ||
      !Array.isArray(w.events) || w.events.length > 12 || !w.events.every(name))
    throw Error("Invalid local world");
}

export function start(id, world, player, updated) {
  const state = { world: createProofWorld(id, world, player), version: 0, updated };
  validate(state);
  return state;
}

export function step(state, action, now) {
  validate(state);
  if (!natural(now) || now < state.updated) throw Error("Check the device clock");
  let world = state.world;
  if (action === "enter") {
    const hours = Math.min(168, Math.floor((now - state.updated) / 3600000));
    if (!hours) return state;
    for (let i = 0; i < hours; i++) world = worldSimulation.advance(world);
  } else if (moves.includes(action)) {
    world = applyWorldAction(world, { type: "move", direction: action });
  } else if (action === "help" || action === "greet") {
    world = applyWorldAction(world, { type: "interact", choice: action });
  } else if (action === "advance") {
    world = applyWorldAction(world, { type: "advance" });
  } else throw Error("Unsupported local action");
  const next = { world, version: state.version + 1, updated: now };
  validate(next);
  return next;
}

async function digest(text) {
  const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(hash), b => b.toString(16).padStart(2, "0")).join("");
}

export async function restore(raw) {
  const { schema, payload, sha256 } = JSON.parse(raw);
  if (schema !== slot || typeof payload !== "string" || await digest(payload) !== sha256)
    throw Error("Damaged or incompatible save");
  const state = JSON.parse(payload);
  validate(state);
  return state;
}

// Call under the browser's exclusive slot lock. Publish a single value last.
export async function save(storage, expected, state) {
  validate(state);
  const payload = JSON.stringify(state);
  const raw = JSON.stringify({ schema: slot, payload, sha256: await digest(payload) });
  if (storage.getItem(slot) !== expected) throw Error("World changed in another tab. Reload to continue.");
  if (expected !== null) storage.setItem(slot + ".previous", expected);
  storage.setItem(slot, raw);
  return raw;
}

export function cells(world) {
  return Array.from({ length: 49 }, (_, i) => {
    const x = i % 7, y = Math.floor(i / 7);
    const at = p => p.x === x && p.y === y;
    return { obstacle: x === 3 && y === 3, player: at(world.player.position), guide: at(world.resident.position) };
  });
}
