import { slot, start, step, restore, save, cells, guideResponse } from "./world.js";

const byId = id => document.getElementById(id);
let raw, state, busy = false;
function paint({ world, version }) {
  const { x, y } = world.player.position;
  const day = world.hour % 24 >= 6 && world.hour % 24 < 18;
  document.body.classList.toggle("night", !day);
  const map = byId("map");
  map.setAttribute("aria-label", "Explorer at " + x + ", " + y + "; guide at 5, 5; rock at 3, 3");
  map.replaceChildren(...cells(world).map(cell => {
    const tile = document.createElement("div");
    for (const [kind, visible] of Object.entries(cell)) {
      if (visible) {
        const piece = document.createElement("i");
        piece.className = kind;
        tile.append(piece);
      }
    }
    return tile;
  }));
  byId("save").textContent = "Saved locally · v" + version;
  byId("clock").textContent = (day ? "☀ Day" : "☾ Night") + " · Hour " + world.hour;
  byId("location").textContent = world.name + " · " + x + ", " + y;
  byId("stats").textContent = world.resident.visits + (world.resident.visits === 1 ? " interaction · " : " interactions · ") + world.resident.reputation + " reputation";
  byId("reply").textContent = guideResponse(world);
  byId("event").textContent = world.events.at(-1);
}

async function run(action) {
  if (busy) return;
  busy = true;
  try {
    await navigator.locks.request(slot, async () => {
      if (action === "open") {
        raw = localStorage.getItem(slot);
        if (raw !== null) state = await restore(raw);
        else {
          const initial = start(crypto.randomUUID(), "Crossroads", "Explorer", Date.now());
          raw = await save(localStorage, null, initial);
          state = initial;
        }
      } else if (action === "recover" && !state) {
        const backup = localStorage.getItem(slot + ".previous");
        const restored = await restore(backup);
        if (raw !== localStorage.getItem(slot)) throw Error("Reload to continue");
        localStorage.setItem(slot, backup);
        raw = backup;
        state = restored;
      } else {
        if (!state) return;
        const next = step(state, action, Date.now());
        if (state === next) {
          byId("event").textContent = "Less than one hour away.";
          return;
        }
        raw = await save(localStorage, raw, next);
        state = next;
      }
      byId("recover").hidden = true;
      paint(state);
    });
  } catch (error) {
    byId("save").textContent = "Save unavailable";
    byId("event").textContent = error.message;
    byId("recover").hidden = !!state || raw == null;
  } finally { busy = false; }
}

for (const button of document.querySelectorAll("[data-act]"))
  button.onclick = () => run(button.dataset.act);
byId("recover").onclick = () => run("recover");
const keys = new Map([["ArrowUp","north"], ["ArrowLeft","west"], ["ArrowDown","south"], ["ArrowRight","east"]]);
window.addEventListener("keydown", event => {
  if (!keys.has(event.key) || event.metaKey || event.altKey || event.ctrlKey) return;
  event.preventDefault();
  run(keys.get(event.key));
});
run("open");
