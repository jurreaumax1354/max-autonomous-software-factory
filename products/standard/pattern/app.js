'use strict';
const $ = id => document.getElementById(id);
const moves=[11,23,38,89,186,308,200,464,416], solutions=[16,5,72,273,84,163,325,186,451,341,471,511];
const initial=()=>({version:2,classic:{},reverse:{},daily:{}});
function scoreMap(o, keys) {return o && typeof o==='object' && !Array.isArray(o) && Object.entries(o).length<=10000 && Object.entries(o).every(([k,v])=>keys.test(k)&&Number.isSafeInteger(v)&&v>0&&v<=1000000);}
function validate(s) {return s && s.version===2 && scoreMap(s.classic,/^(?:[0-9]|1[01])$/) && scoreMap(s.reverse,/^(?:[0-9]|1[01])$/) && scoreMap(s.daily,/^\d{4}-\d{2}-\d{2}$/);}
function migrate(old) {if(!scoreMap(old,/^(?:[0-9]|1[01])$/))throw Error('Earlier Pattern Lab data is invalid.');return {...initial(),classic:{...old}};}
const db=StandardStore.open(localStorage,'pattern-standard-v2','pattern-v1',initial,migrate,validate);
if(db.error){$('message').textContent=db.error;$('app').hidden=true;} else {
  let mode='classic',level=0,remaining=solutions[0],history=[], won=false, activeDay=null;
  const tiles=moves.map((_,i)=>{const b=document.createElement('button'); b.onclick=()=>flip(i);document.querySelector('.grid').append(b);return b;});
  const day=()=>new Date().toISOString().slice(0,10);
  function puzzleIndex(){if(mode!=='daily')return level;const [y,m,d]=activeDay.split('-').map(Number);return (y*372+m*31+d)%solutions.length;}
  function reset(){activeDay=day();remaining=solutions[puzzleIndex()];history=[];won=false;draw();}
  function draw(){let mask=mode==='reverse'?0:511;moves.forEach((m,i)=>{if(remaining&(1<<i))mask^=m;});
    tiles.forEach((b,i)=>{const lit=!!(mask&(1<<i));b.setAttribute('aria-pressed',String(lit));b.setAttribute('aria-label','Tile '+(i+1)+(lit?', diamond':', ring'));b.disabled=won;});
    $('level').textContent=mode==='daily'?'Daily · '+activeDay:'Board '+(level+1)+' / 12';$('moves').textContent=history.length+' flips';
    $('undo').disabled=!history.length||won;$('next').disabled=!won||mode==='daily';$('status').textContent=won?'Solved!': 'Find the pattern.';
    const count=Object.keys(db.state.classic).length+Object.keys(db.state.reverse).length;
    $('progress').textContent=count+' of 24 collection boards completed · '+Object.keys(db.state.daily).length+' daily puzzles';
    $('awards').replaceChildren();for(const label of [count>=1?'First solve':'First solve · locked',count>=12?'Collector':'Collector · locked',Object.keys(db.state.daily).length>=1?'Daily explorer':'Daily explorer · locked']){const li=document.createElement('li');li.textContent=label;$('awards').append(li);}}
  function flip(i){if(won)return;history.push(remaining);remaining^=1<<i;if(!remaining){const next=structuredClone(db.state),key=mode==='daily'?activeDay:String(level),scores=next[mode];scores[key]=Math.min(scores[key]||Infinity,history.length);try{db.update(next);won=true;}catch(e){remaining=history.pop();$('message').textContent='Unable to save progress: '+e.message;}}draw();}
  $('mode').onchange=e=>{mode=e.target.value;level=0;reset();};$('reset').onclick=reset;
  $('undo').onclick=()=>{if(history.length){remaining=history.pop();draw();}};
  $('next').onclick=()=>{level=(level+1)%solutions.length;reset();tiles[0].focus();};
  $('hint').onclick=()=>{$('status').textContent='Try tile '+(32-Math.clz32(remaining&-remaining))+'.';};
  document.addEventListener('keydown',e=>{if(!e.repeat&&!e.altKey&&!e.ctrlKey&&!e.metaKey&&/^[1-9]$/.test(e.key)&&!['INPUT','SELECT'].includes(e.target.tagName))flip(Number(e.key)-1);});
  $('export').onclick=()=>{const a=document.createElement('a'),url=URL.createObjectURL(new Blob([db.export()],{type:'application/json'}));a.href=url;a.download='max-pattern-standard.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
  $('import').onchange=async e=>{try{const f=e.target.files[0];if(!f)return;if(f.size>1000000)throw Error('File is too large.');if(!confirm('Replace Standard progress with this backup?'))return;db.import(await f.text());$('message').textContent='Backup restored.';reset();}catch(err){$('message').textContent=err.message;}finally{e.target.value='';}};
  window.addEventListener('storage',e=>{if(e.key==='pattern-standard-v2')location.reload();});reset();
}
