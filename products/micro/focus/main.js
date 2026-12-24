'use strict';
const el = id => document.getElementById(id);
const presets = [...document.querySelectorAll('nav button')];
const valid = n => Number.isInteger(n) && n >= 1 && n <= 120;
const stamp = n => Number.isSafeInteger(n) && n > 0 && n < 8640000000000000;
let state = {minutes:25, custom:null, left:1500000, end:null, sessions:[]};
try {
  const s = JSON.parse(localStorage.getItem('focus-v1'));
  if (s && valid(s.minutes) && (!s.custom || valid(s.custom)) &&
      Number.isSafeInteger(s.left) && s.left >= 0 && s.left <= s.minutes*60000 &&
      (s.end === null || stamp(s.end)) && Array.isArray(s.sessions) &&
      s.sessions.every(row => stamp(row.end) && valid(row.minutes))) state = s;
} catch {}
function save() {
  try { localStorage.setItem('focus-v1', JSON.stringify(state)); }
  catch { el('status').textContent = 'Storage unavailable. Keep this tab open.'; }
}
function tick() {
  if (state.end) {
    state.left = Math.max(0, Math.min(state.minutes*60000, state.end-Date.now()));
    if (!state.left) {
      state.sessions.push({end:state.end, minutes:state.minutes});
      state.end = null;
      el('status').textContent = 'Session complete. Take a break!';
      save();
    }
  }
  const seconds = Math.ceil(state.left/1000);
  const pad = n => String(n).padStart(2,'0');
  el('time').textContent = pad(Math.floor(seconds/60)) + ':' + pad(seconds%60);
  el('progress').setAttribute('stroke-dashoffset',100-state.left/(state.minutes*600));
  el('mode').textContent = state.end ? 'Focusing' : !seconds ? 'Complete' :
    state.left === state.minutes*60000 ? 'Ready' : 'Paused';
  el('toggle').textContent = state.end ? 'Pause' : el('mode').textContent === 'Paused' ? 'Resume' : 'Start';
  el('count').textContent = state.sessions.length + ' completed';
  for (const button of presets) {
    button.disabled = !!state.end;
    button.setAttribute('aria-pressed', String(parseInt(button.textContent,10) === state.minutes));
  }
  el('save').disabled = !!state.end;
}
function reset(minutes) {
  Object.assign(state,{minutes, end:null, left:minutes*60000});
  el('status').textContent = '';
  save();
  tick();
}
function custom(minutes) {
  if ([15,25,50].includes(minutes)) { if (presets.length === 4) presets.pop().remove(); return; }
  if (presets.length === 3) {
    const b = document.createElement('button');
    document.querySelector('nav').append(b);
    presets.push(b);
  }
  presets[3].textContent = minutes + ' min';
  presets[3].onclick = () => reset(minutes);
  el('minutes').value = minutes;
}
presets.forEach(b => b.onclick = () => reset(parseInt(b.textContent,10)));
if (state.custom) custom(state.custom);
el('save').onclick = () => {
  if (!el('minutes').reportValidity()) return;
  state.custom = el('minutes').valueAsNumber;
  custom(state.custom);
  reset(state.custom);
};
el('toggle').onclick = () => {
  const running = state.end;
  tick();
  if (running && !state.end) return;
  if (!state.left) reset(state.minutes);
  state.end = running ? null : Date.now()+state.left;
  save();
  tick();
};
el('reset').onclick = () => reset(state.minutes);
el('export').onclick = () => {
  const rows = state.sessions.map(s => new Date(s.end).toISOString()+','+s.minutes);
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob(['completed_utc,minutes\n'+rows.join('\n')],{type:'text/csv'}));
  link.download = 'max-focus.csv';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href),1000);
};
el('clear').onclick = () => {
  if (confirm('Delete all completed sessions?')) {
    state.sessions = [];
    save();
    tick();
  }
};
window.addEventListener('storage', e => { if (e.key === 'focus-v1') location.reload(); });
tick();
setInterval(tick,250);
