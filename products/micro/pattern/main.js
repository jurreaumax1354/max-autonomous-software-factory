'use strict';
const el = id => document.getElementById(id);
const moves = [11, 23, 38, 89, 186, 308, 200, 464, 416];
const solutions = [16, 5, 72, 273, 84, 163, 325, 186, 451, 341, 471, 511];
const tiles = moves.map((_, i) => {
  const tile = document.createElement('button');
  tile.onclick = () => flip(i);
  document.querySelector('.grid').append(tile);
  return tile;
});
let level = 0, remaining, historyStack, best = {};
try { best = Object.assign({}, JSON.parse(localStorage.getItem('pattern-v1') || '{}')); } catch {}
function draw() {
  let mask = 511;
  moves.forEach((move, i) => { if (remaining & (1 << i)) mask ^= move; });
  tiles.forEach((tile, i) => {
    const lit = Boolean(mask & (1 << i));
    tile.setAttribute('aria-pressed', String(lit));
    tile.setAttribute('aria-label', 'Tile ' + (i+1) + (lit ? ', diamond' : ', ring'));
    tile.disabled = !remaining;
  });
  el('level').textContent = 'Board ' + (level+1) + ' / ' + solutions.length;
  el('score').textContent = historyStack.length + ' flips';
  el('undo').disabled = !historyStack.length || !remaining;
  el('next').disabled = !!remaining;
  el('next').textContent = level === solutions.length-1 ? 'Replay' : 'Next';
  el('status').textContent = remaining ? 'Find the pattern.' :
    level === solutions.length-1 ? 'Collection complete!' : 'Solved! Next board unlocked.';
  if (!remaining) {
    best[level] = Math.min(best[level] || Infinity, historyStack.length);
    try { localStorage.setItem('pattern-v1', JSON.stringify(best)); } catch {}
    el('next').focus();
  }
  el('best').textContent = 'Best · ' + (best[level] || '—') + ' flips';
}
function flip(i) {
  if (!remaining) return;
  historyStack.push(remaining);
  remaining ^= 1 << i;
  draw();
}
function reset() {
  historyStack = [];
  remaining = solutions[level];
  draw();
}
el('reset').onclick = reset;
el('next').onclick = () => { level = (level+1) % solutions.length; reset(); tiles[0].focus(); };
el('undo').onclick = () => { remaining = historyStack.pop(); draw(); };
el('hint').onclick = () => {
  if (remaining) el('status').textContent = 'Try tile ' + (32 - Math.clz32(remaining & -remaining)) + '.';
};
document.addEventListener('keydown', e => {
  if (!e.repeat && !e.altKey && !e.metaKey && !e.ctrlKey && /^[1-9]$/.test(e.key)) flip(Number(e.key)-1);
});
reset();
