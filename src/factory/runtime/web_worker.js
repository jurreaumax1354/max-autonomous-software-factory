// Generated per application scope. Never delete another deployment's caches.
const inventory = __FILES__;
const prefix = "factory:" + self.registration.scope + ":";
const version = prefix + "__VERSION__";
const digest = async response => Array.from(new Uint8Array(
  await crypto.subtle.digest("SHA-256", await response.clone().arrayBuffer())
), byte => byte.toString(16).padStart(2, "0")).join("");

self.addEventListener("install", event => event.waitUntil((async () => {
  const cache = await caches.open(version);
  try {
    for (const [path, expected] of Object.entries(inventory)) {
      const response = await fetch(path, {cache: "no-store", credentials: "omit"});
      if (!response.ok || await digest(response) !== expected) throw Error("invalid shell");
      await cache.put(path, response);
    }
    await self.skipWaiting();
  } catch (error) {
    await caches.delete(version);
    throw error;
  }
})()));

self.addEventListener("activate", event => event.waitUntil((async () => {
  for (const key of await caches.keys()) {
    if (key.startsWith(prefix) && key !== version) await caches.delete(key);
  }
  await self.clients.claim();
})()));

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET" || !request.url.startsWith(self.registration.scope)) return;
  const path = request.url.slice(self.registration.scope.length) || "index.html";
  if (!Object.hasOwn(inventory, path)) return;
  event.respondWith((async () => {
    const cached = await (await caches.open(version)).match(path);
    if (!cached || await digest(cached) !== inventory[path]) return Response.error();
    return cached;
  })());
});
