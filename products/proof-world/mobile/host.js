// Synchronous model ABI. The native host owns rendering, checksums and atomic storage.
globalThis.proofWorld = function (action, saved, now) {
  if (typeof saved !== "string" || !Number.isSafeInteger(now) || now < 0)
    throw Error("Invalid host input");
  let state;
  if (saved === "") {
    if (action !== "open") throw Error("Open a world first");
    state = start("proof-world.local", "Crossroads", "Explorer", now);
  } else {
    const envelope = JSON.parse(saved);
    if (envelope.schema !== "proof-world-mobile/v1") throw Error("Unsupported save");
    state = envelope.state;
    validate(state);
    if (action !== "open") state = step(state, action, now);
  }
  const { world } = state;
  return JSON.stringify({
    save: JSON.stringify({ schema: "proof-world-mobile/v1", state }),
    cells: cells(world), hour: world.hour, ...world.player.position,
    reputation: world.resident.reputation, visits: world.resident.visits,
    reply: guideResponse(world), event: world.events[world.events.length - 1]
  });
};
