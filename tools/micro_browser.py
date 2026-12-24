"""Run on a reserved U03 preview with fresh local sample data."""
import argparse
import json
from pathlib import Path

from tools.web_browser import command, evaluate, ORIGIN

LAYOUT = """
const controls = Array.from(document.querySelectorAll('button,input')).filter(b=>b.offsetWidth);
return {ok: document.documentElement.scrollWidth<=innerWidth &&
  controls.every(b=>b.offsetHeight>=44 && (b.textContent || b.labels?.length || b.ariaLabel)) &&
  document.documentElement.lang==='en' && !!document.querySelector('h1') &&
  performance.getEntriesByType('resource').every(r=>new URL(r.name).origin===location.origin),
  width:innerWidth, controls:controls.length, load:performance.getEntriesByType('navigation')[0].loadEventEnd};
"""

GAME = r"""
const tiles = [...document.querySelectorAll('.grid button')];
const $ = id=>document.getElementById(id);
const lit = ()=>tiles.every(b=>b.ariaPressed==='true');
if (!lit()) return {ok:false, reason:'keyboard'};
$('next').click();
tiles[0].click();
$('undo').click();
if (!$('undo').disabled) return {ok:false};
for(let i=2; i<=12; i++){
  for(let j=0; j<9 && !lit(); j++){
    $('hint').click();
    tiles[Number($('status').textContent.match(/\d/)[0])-1].click();
  }
  if(!lit() || $('next').disabled) return {ok:false, board:i};
  $('next').click();
}
return {ok:$('level').textContent==='Board 1 / 12' && $('best').textContent.includes('1 flips'),boards:12};
"""

TIMER = """
const $ = id=>document.getElementById(id);
$('minutes').value='1';
$('save').click();
$('toggle').click();
await new Promise(resolve=>setTimeout(resolve,100));
$('toggle').click();
if ($('toggle').textContent!=='Resume') return {ok:false};
$('toggle').click();
return {ok:$('mode').textContent==='Focusing'};
"""

EXPORT = """
const $ = id=>document.getElementById(id);
if (!$('count').textContent.includes('1 completed')) return {ok:false};
let csv; const original = URL.createObjectURL;
const click=HTMLAnchorElement.prototype.click;
try {
  URL.createObjectURL = blob=>{csv=blob.text(); return original(blob);}; HTMLAnchorElement.prototype.click=()=>{};
  $('export').click();
  const text=await csv;
  return {ok:text.startsWith('completed_utc,minutes') && text.endsWith(',1')};
} finally { URL.createObjectURL=original; HTMLAnchorElement.prototype.click=click; }
"""


def run(root):
    results = {}
    for name in ('pattern', 'focus'):
        command('open', ORIGIN + '/' + name + '/')
        key = name + '-v1'
        saved = evaluate(f"return {{ok:true, data:localStorage.getItem('{key}')}};")
        try:
            evaluate(f"localStorage.removeItem('{key}');return {{ok:true}};")
            command('reload')
            results[name] = exercise(root, name)
        finally:
            value = json.dumps(saved['data'])
            evaluate(f"if({value}!==null) localStorage.setItem('{key}',{value}); "
                     f"else localStorage.removeItem('{key}'); return {{ok:true}};")
            command('reload')
    print(json.dumps(results, indent=2))


def exercise(root, name):
    command('errors', '--clear')
    rows = []
    for width in (375, 1280):
        command('set', 'viewport', str(width), '850')
        rows.append(evaluate(LAYOUT))
    command('screenshot', str((root / (name + '.png')).resolve()))
    if name == 'pattern':
        command('press', '5')
        rows.append(evaluate(GAME))
    else:
        rows.append(evaluate(TIMER))
        command('reload')
        rows.append(evaluate("""
          const original=Date.now;
          try {
            Date.now=()=>original()+61000;
            await new Promise(resolve=>setTimeout(resolve,500));
            return {ok:document.getElementById('mode').textContent==='Complete'};
          } finally { Date.now=original; }
        """))
        command('reload')
        rows.append(evaluate(EXPORT))
    if command('errors'):
        raise ValueError('unexpected page errors')
    return rows


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root', type=Path)
    run(cli.parse_args().root)
