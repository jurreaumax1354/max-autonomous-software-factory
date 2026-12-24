'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const sandbox = {}; vm.createContext(sandbox);
vm.runInContext(fs.readFileSync('products/standard/shared/store.js', 'utf8'), sandbox);
const open = sandbox.StandardStore.open;
const valid = s => !!s && s.version === 2 && Number.isInteger(s.count) && s.count >= 0;
const defaults = () => ({version:2,count:0});
const migrate = s => ({version:2,count:s.count});
function storage(entries={}) { return {data:{...entries},getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=v}}; }

test('legacy migration keeps source and persists valid derived data',()=>{
  const s=storage({old:'{"count":3}'}), db=open(s,'new','old',defaults,migrate,valid);
  assert.equal(db.state.count,3);assert.equal(s.data.old,'{"count":3}');assert.equal(JSON.parse(s.data.new).version,2);
});
test('invalid or future data is not replaced with defaults',()=>{
  for(const raw of ['{bad','{"version":3,"count":3}','{"version":2,"count":-1}']) {
    const s=storage({new:raw}); const db=open(s,'new','old',defaults,migrate,valid);
    assert.equal(db.state,null);assert.ok(db.error);assert.equal(s.data.new,raw);assert.throws(()=>db.update(defaults()));
  }
});
test('invalid import and failed write leave current state untouched',()=>{
  const s=storage(),db=open(s,'new','old',defaults,migrate,valid);
  db.update({version:2,count:2}); const before=s.data.new;
  for(const raw of ['{}','{bad',JSON.stringify({version:3,count:10})]) assert.throws(()=>db.import(raw));
  assert.equal(s.data.new,before); s.setItem=()=>{throw Error('quota')};
  assert.throws(()=>db.update({version:2,count:4}));assert.equal(db.state.count,2);
});
test('export and restore preserve the saved state',()=>{
  const s=storage(),db=open(s,'new','old',defaults,migrate,valid);
  db.update({version:2,count:9});const backup=db.export();db.update(defaults());db.import(backup);
  assert.equal(db.state.count,9);assert.equal(JSON.parse(s.data.new).count,9);
});
