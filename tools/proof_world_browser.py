"""Qualify the reopened ZIP on the reserved U03 origin, never the intake tree."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from factory.runtime.web_package import inventory
from tools.web_browser import ROOT, ORIGIN, command, evaluate, lifecycle

# The product's CSP denies fetch. Inspect served bytes from the neutral staging page.
RESOURCES = """
const types={html:'text/html',js:'javascript',css:'text/css',json:'application/json',txt:'text/plain',png:'image/png',webmanifest:'manifest+json'};
for (const [path,hash] of Object.entries(FILES)){
  const r=await fetch(BASE+path,{cache:'no-store',redirect:'error'});
  const digest=await crypto.subtle.digest('SHA-256',await r.arrayBuffer());
  const sum=Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('');
  if(!r.ok || sum!==hash || !r.headers.get('content-type')?.includes(types[path.split('.').pop()]))
    return {ok:false,path};
}
return {ok:!navigator.serviceWorker.controller && localStorage.getItem(key)===null &&
  localStorage.getItem(key+'.previous')===null, files:Object.keys(FILES).length};
"""
STATE = """
const key='max.proof-world.v1';
const read=()=>JSON.parse(JSON.parse(localStorage.getItem(key)).payload);
const label=id=>document.getElementById(id).textContent;
const wait=async test=>{
  for(let n=0;n<100;n++){if(test())return;await new Promise(r=>setTimeout(r,20))}
  throw Error('World did not reach expected state');
};
"""
VIEW = """
await wait(()=>label('save').startsWith('Saved locally'));
const version=read().version;
document.querySelector('[data-act="greet"]').click();
await wait(()=>label('save')==='Saved locally · v'+(version+1));
const w=read().world;
const box=document.getElementById('map').getBoundingClientRect();
const ok=box.width>0 && box.right<=innerWidth && document.documentElement.scrollWidth<=innerWidth &&
  document.querySelectorAll('#map div').length===49 &&
  ['player','guide','obstacle'].every(c=>document.querySelector('#map .'+c)?.getBoundingClientRect().width>0) &&
  w.resident.visits===version+1 && w.resident.reputation===version+1;
return {ok,width:innerWidth,buttons:document.querySelectorAll('button').length,
        interaction:ok,errors:[],agent:navigator.userAgent,
        load_ms:performance.getEntriesByType('navigation')[0].loadEventEnd};
"""
EXERCISE = """
await wait(()=>label('save')==='Saved locally · v3');
for (const action of ['south','east','south','help','advance']){
  const v=read().version;
  document.querySelector('[data-act="'+action+'"]').click();
  await wait(()=>label('save')==='Saved locally · v'+(v+1));
}
const {world,version}=read();
const p=world.player.position;
const current=localStorage.getItem(key);
const original=Storage.prototype.setItem;
try {
  Storage.prototype.setItem=function(k,v){
    if(k===key)throw Error('Interrupted test write');
    return original.call(this,k,v);
  };
  document.querySelector('[data-act="west"]').click();
  await wait(()=>label('event')==='Interrupted test write');
} finally { Storage.prototype.setItem=original; }
return {ok:version===8 && p.x===3 && p.y===2 && world.events[5]==='Player moved' &&
  world.events[6]==='Movement blocked' && world.hour===9 && world.resident.reputation===4 &&
  label('reply').includes('remember your help') && current===localStorage.getItem(key),
  version,position:p,hour:world.hour,reputation:world.resident.reputation,
  events:world.events,interrupted_write:current===localStorage.getItem(key)};
"""


def offline_world(files, job):
    hashes = inventory({k: v for k, v in files.items() if k != "sw.js"})
    shell = evaluate("""
        const scope=new URL('./',location).href;
        const keys=(await caches.keys()).filter(k=>k.startsWith('factory:'+scope+':'));
        const controller=navigator.serviceWorker.controller;
        if(keys.length!==1 || controller?.scriptURL!==scope+'sw.js' ||
           document.querySelector('link[rel=manifest]').href!==scope+'manifest.webmanifest')
          return {ok:false,keys};
        const cache=await caches.open(keys[0]);
        const hashes=HASHES;
        for(const [path,hash] of Object.entries(hashes)){
          const response=await fetch(path);
          const bytes=await crypto.subtle.digest('SHA-256',await response.arrayBuffer());
          if(!response.ok || Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,'0')).join('')!==hash)
            return {ok:false,path};
        }
        return {ok:!navigator.onLine && (await cache.keys()).length===Object.keys(hashes).length,
                cache:keys[0],scope,verified:Object.keys(hashes).length};
    """.replace("HASHES", json.dumps(hashes)))
    return dict(ok=True, shell=shell, **exercise_world(job, offline=True))


def exercise_world(job, offline=False):
    views = []
    for width in (375, 1280):
        command("set", "viewport", str(width), "800")
        view = evaluate(STATE + VIEW)
        if view["width"] != width:
            raise ValueError("wrong viewport")
        views.append(view)
    command("press", "ArrowRight")
    result = evaluate(STATE + EXERCISE)
    command("reload")
    restored = evaluate(STATE + """
        await wait(()=>label('save')==='Saved locally · v8');
        return {ok:(OFFLINE ? !navigator.onLine : true) && label('location').endsWith('3, 2') && label('clock').includes('Hour 9') &&
          label('reply').includes('remember your help') && read().world.resident.reputation===4};
    """.replace("OFFLINE", json.dumps(offline)))
    if command("errors") or (not offline and "[error]" in command("console").lower()):
        raise ValueError("Chromium diagnostics failed")
    command("screenshot", str((job / "browser.png").resolve()))
    return dict(viewports=views, exercise=result, reload=restored)


def qualify(files, job):
    with TemporaryDirectory(dir=ROOT) as temp:
        folder = Path(temp)
        base = f"{ORIGIN}/{folder.name}/"
        for name, data in files.items():
            path = folder / name
            if not path.resolve().is_relative_to(folder):
                raise ValueError("outside preview")
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(data)
        command("open", ORIGIN)
        mime = evaluate(STATE + RESOURCES.replace("FILES", json.dumps(inventory(files))).replace(
            "BASE", json.dumps(base)))
        command("errors", "--clear")
        command("console", "--clear")
        try:
            command("open", base)
            if "sw.js" in files:
                checks = lifecycle(folder, files, lambda: offline_world(files, job))
                launch = checks["offline_launch"]
                if (checks["updated"]["cache"] == checks["restored"]["cache"]
                        or checks["restored"]["cache"] != launch["shell"]["cache"]
                        or checks["interrupted"]["cache"] != checks["restored"]["cache"]):
                    raise ValueError("incorrect cache transition")
                return dict(origin=base, mime=mime, lifecycle=checks, viewports=launch["viewports"],
                            installed_launch="BLOCKED")
            return dict(origin=base, mime=mime, console_errors=0, **exercise_world(job))
        finally:
            evaluate(STATE + """
                if(location.href!==EXPECTED)return {ok:false};
                const reg=await navigator.serviceWorker.getRegistration();
                if(reg?.scope===location.href)await reg.unregister();
                for(const name of await caches.keys())
                  if(name.startsWith('factory:'+location.href+':'))await caches.delete(name);
                localStorage.removeItem(key);
                localStorage.removeItem(key+'.previous');
                return {ok:true};
            """.replace("EXPECTED", json.dumps(base)))
            command("open", ORIGIN)
