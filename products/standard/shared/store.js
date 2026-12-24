'use strict';
// Local state only. A migration never removes or overwrites its source.
(function (root) {
  function open(storage, key, legacyKey, defaults, migrate, validate) {
    let state, error = null;
    try {
      const raw = storage.getItem(key);
      if (raw !== null) {
        state = JSON.parse(raw);
        if (!validate(state)) throw new Error('Saved data is invalid or from a newer version. Export or repair it before continuing.');
      } else {
        const legacy = storage.getItem(legacyKey);
        state = legacy === null ? defaults() : migrate(JSON.parse(legacy));
        if (!validate(state)) throw new Error('The earlier save cannot be migrated safely.');
        if (legacy !== null) storage.setItem(key, JSON.stringify(state));
      }
    } catch (e) { state = null; error = e.message || 'Storage is unavailable.'; }
    return {
      get state() { return state; }, get error() { return error; },
      update(next) {
        if (!state) throw new Error('Data is unavailable. No changes were saved.');
        if (!validate(next)) throw new Error('Invalid data; no changes were saved.');
        storage.setItem(key, JSON.stringify(next));
        state = next;
      },
      import(raw) {
        if (!state) throw new Error('Data is unavailable. No changes were saved.');
        if (raw.length > 1000000) throw new Error('File is too large.');
        const next = JSON.parse(raw);
        if (!validate(next)) throw new Error('Unsupported or invalid file.');
        this.update(next);
      },
      export() { if (!state) throw new Error('Data is unavailable.'); return JSON.stringify(state, null, 2); }
    };
  }
  root.StandardStore = {open};
})(globalThis);
