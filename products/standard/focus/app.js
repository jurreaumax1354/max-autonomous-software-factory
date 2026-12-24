'use strict';
const $ = id => document.getElementById(id);
const validMinutes = n => Number.isInteger(n) && n >= 1 && n <= 120;
const validTime = n => Number.isSafeInteger(n) && n > 0 && n < 8640000000000000;
const validName = (s, max) => typeof s === 'string' && s.trim().length > 0 && s.length <= max;
const initial = () => ({version:2, selected:1, nextId:2, workspaces:[{id:1,name:'My workspace',goals:[],sessions:[],minutes:25,left:1500000,end:null}]});
function validate(s) {
  return s && s.version === 2 && Array.isArray(s.workspaces) && s.workspaces.length > 0 && s.workspaces.length <= 50 && Number.isSafeInteger(s.nextId) &&
    new Set(s.workspaces.map(w=>w.id)).size === s.workspaces.length && s.workspaces.some(w=>w.id === s.selected) &&
    s.workspaces.every(w => Number.isSafeInteger(w.id) && w.id > 0 && w.id < s.nextId && validName(w.name,60) &&
      Array.isArray(w.goals) && w.goals.length <= 200 && w.goals.every(g=>validName(g,120)) &&
      Array.isArray(w.sessions) && w.sessions.length <= 10000 && w.sessions.every(x=>validTime(x.end) && validMinutes(x.minutes)) &&
      validMinutes(w.minutes) && Number.isSafeInteger(w.left) && w.left >= 0 && w.left <= w.minutes*60000 && (w.end === null || validTime(w.end)));
}
function migrate(s) {
  const base = initial(), w = base.workspaces[0];
  if (!s || !validMinutes(s.minutes) || !Number.isSafeInteger(s.left) || s.left < 0 || s.left > s.minutes*60000 ||
      !(s.end === null || validTime(s.end)) || !Array.isArray(s.sessions) || !s.sessions.every(x=>validTime(x.end)&&validMinutes(x.minutes))) throw Error('Focus Timer data is invalid.');
  Object.assign(w,{minutes:s.minutes,left:s.left,end:s.end,sessions:s.sessions.map(x=>({end:x.end,minutes:x.minutes}))});
  return base;
}
const db = StandardStore.open(localStorage,'focus-studio-v2','focus-v1',initial,migrate,validate);
if (db.error) { $('message').textContent = db.error; $('app').hidden = true; }
else {
  const current = () => db.state.workspaces.find(w=>w.id===db.state.selected);
  const change = fn => { try { const next=structuredClone(db.state); fn(next); db.update(next); draw(); } catch(e) { $('message').textContent=e.message; } };
  function draw() {
    const w=current(), select=$('workspaces'); select.replaceChildren();
    for(const x of db.state.workspaces) { const o=document.createElement('option'); o.value=x.id; o.textContent=x.name; o.selected=x.id===w.id; select.append(o); }
    $('goals').replaceChildren();
    w.goals.forEach((g,i)=>{const li=document.createElement('li'),b=document.createElement('button'); li.append(document.createTextNode(g+' ')); b.textContent='Remove'; b.setAttribute('aria-label','Remove goal '+g); b.onclick=()=>change(s=>s.workspaces.find(x=>x.id===s.selected).goals.splice(i,1)); li.append(b); $('goals').append(li);});
    $('minutes').value=w.minutes; $('minutes').disabled=!!w.end;
    $('toggle').textContent=w.end?'Pause':w.left<w.minutes*60000?'Resume':'Start';
    $('analytics').textContent=w.sessions.length+' completed sessions · '+w.sessions.reduce((a,x)=>a+x.minutes,0)+' minutes';
    const seconds=Math.ceil(w.left/1000), pad=n=>String(n).padStart(2,'0'); $('clock').textContent=pad(Math.floor(seconds/60))+':'+pad(seconds%60);
  }
  function tick() { const w=current(); if(!w.end) return; const left=Math.max(0,Math.min(w.minutes*60000,w.end-Date.now()));
    if(left===0) change(s=>{const x=s.workspaces.find(y=>y.id===s.selected); x.sessions.push({end:x.end,minutes:x.minutes}); x.end=null; x.left=0;});
    else { const seconds=Math.ceil(left/1000),pad=n=>String(n).padStart(2,'0'); $('clock').textContent=pad(Math.floor(seconds/60))+':'+pad(seconds%60); }
  }
  $('workspace-form').onsubmit=e=>{e.preventDefault(); const name=$('workspace-name').value.trim(); if(!validName(name,60)) return; change(s=>{s.workspaces.push({id:s.nextId,name,goals:[],sessions:[],minutes:25,left:1500000,end:null}); s.selected=s.nextId++;}); e.target.reset();};
  $('workspaces').onchange=e=>change(s=>{s.selected=Number(e.target.value);});
  $('goal-form').onsubmit=e=>{e.preventDefault();const goal=$('goal-name').value.trim(); if(!validName(goal,120)) return;change(s=>s.workspaces.find(w=>w.id===s.selected).goals.push(goal));e.target.reset();};
  $('toggle').onclick=()=>change(s=>{const w=s.workspaces.find(x=>x.id===s.selected);if(w.end){w.left=Math.max(0,Math.min(w.minutes*60000,w.end-Date.now()));if(w.left===0)w.sessions.push({end:w.end,minutes:w.minutes});w.end=null;} else {if(!w.left)w.left=w.minutes*60000;w.end=Date.now()+w.left;}});
  $('reset').onclick=()=>change(s=>{const w=s.workspaces.find(x=>x.id===s.selected); w.end=null;w.left=w.minutes*60000;});
  $('minutes').onchange=e=>{const n=e.target.valueAsNumber;if(validMinutes(n)) change(s=>{const w=s.workspaces.find(x=>x.id===s.selected);w.minutes=n;w.left=n*60000;});};
  $('export').onclick=()=>{const a=document.createElement('a'), url=URL.createObjectURL(new Blob([db.export()],{type:'application/json'}));a.href=url;a.download='max-focus-studio.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
  $('import').onchange=async e=>{try {const f=e.target.files[0];if(!f)return;if(f.size>1000000)throw Error('File is too large.'); if(!confirm('Replace Studio data with this backup?'))return; db.import(await f.text());$('message').textContent='Backup restored.';draw();} catch(err){$('message').textContent=err.message;} finally{e.target.value='';}};
  window.addEventListener('storage',e=>{if(e.key==='focus-studio-v2')location.reload();}); draw();tick();setInterval(tick,250);
}
