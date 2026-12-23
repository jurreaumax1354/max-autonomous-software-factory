"""Local shared Chromium qualification, serialized by the operator."""

import json
from pathlib import Path
from shutil import rmtree
import subprocess
from tempfile import mkdtemp

from factory.runtime.web_package import inventory, worker

ROOT = Path("/tmp/u03-preview")
ORIGIN = "http://127.0.0.1:8743"


def command(*args):
    result = subprocess.run(["/usr/local/bin/coderabbit-agent-browser", *args],
                            capture_output=True, text=True, timeout=20, check=True)
    return result.stdout.strip()


def evaluate(js):
    value = json.loads(command("eval", "(async()=>{" + js + "})()"))
    if not isinstance(value, dict) or not value.get("ok"):
        raise ValueError(f"browser check failed: {value}")
    return value


SMOKE = """
const btn=document.querySelector('button[data-count]');
const before=btn?.dataset.count;
const main=document.querySelector('main');
const box=main?.getBoundingClientRect();
const visible=!!box && box.width>0 && box.height>0 && main.checkVisibility({opacityProperty:true,visibilityProperty:true});
if(btn)btn.click();
const ok=window.factoryReady && !window.factoryErrors.length &&
  document.documentElement.scrollWidth<=innerWidth &&
  [...document.images].every(i=>i.complete && i.naturalWidth && i.hasAttribute('alt')) &&
  document.title && document.documentElement.lang &&
  [...document.querySelectorAll('button')].every(b=>b.innerText.trim()) &&
  (!btn || btn.innerText===btn.dataset.count);
return {ok:!!ok,visible,initialized:window.factoryReady===true,
        counter_step:!!btn && Number(btn.dataset.count)===Number(before)+1,
        interaction:!!btn && before!==btn.dataset.count,width:innerWidth,errors:window.factoryErrors,buttons:document.querySelectorAll('button').length,
        load_ms:performance.getEntriesByType('navigation')[0].loadEventEnd,agent:navigator.userAgent};
"""


def lifecycle(root, files, offline_probe=None):
    result = {}
    result["install"] = evaluate("""
        const r=await navigator.serviceWorker.ready;
        const m=await (await fetch('manifest.webmanifest')).json();
        for(const icon of m.icons){
          const img=new Image();img.src=icon.src;await img.decode();
          if(img.naturalWidth+'x'+img.naturalHeight!==icon.sizes)throw Error('icon');
        }
        for(let i=0;i<30 && !window.installOffered;i++)await new Promise(r=>setTimeout(r,100));
        return {ok:isSecureContext && !!window.installOffered && !!r.active && m.icons.length===2 && m.display==='standalone'
                && m.scope==='./' && m.start_url==='./index.html' && !!m.name && !!m.short_name,
                installOffered:!!window.installOffered,secure:isSecureContext,active:r.active.state};
    """)
    command("reload")
    result["controlled"] = evaluate("return {ok:!!navigator.serviceWorker.controller};")
    try:
        command("set", "offline", "on")
        result["offline"] = evaluate("""
          const res=await fetch('index.html');
          let failed=false;
          try{await fetch('not-cached.txt')}catch{failed=true}
          return {ok:res.ok && failed,uncachedFailed:failed};
        """)
        command("reload")
        result["offline_launch"] = offline_probe() if offline_probe else evaluate(SMOKE)
    finally:
        command("set", "offline", "off")

    # A changed candidate with a missing asset must not overwrite the current cache.
    install = """
        const reg=await navigator.serviceWorker.register('./sw.js?attempt='+ATTEMPT);
        const w=reg.installing || reg.waiting || reg.active;
        await new Promise((resolve,reject)=>{
          const check=()=>{if(['activated','redundant'].includes(w.state))resolve()};
          w.addEventListener('statechange',check);check();
          setTimeout(()=>reject(Error('update timeout')),5000);
        });
        const keys=(await caches.keys()).filter(k=>k.startsWith('factory:'+reg.scope+':'));
        return {ok:w.state===STATE && keys.length===1 &&
          (await (await fetch('runtime.js')).text()).includes('updated-shell')===UPDATED,
          state:w.state,cache:keys[0]};
    """
    shell = {name: data for name, data in files.items() if name != "sw.js"}
    for index, (key, expected, changed) in enumerate([
            ("interrupted", "redundant", False), ("updated", "activated", True),
            ("restored", "activated", False)]):
        candidate = dict(shell)
        if key == "interrupted":
            candidate["missing.js"] = b"missing"
        if changed:
            candidate["runtime.js"] += b"// updated-shell"
        (root / "runtime.js").write_bytes(candidate["runtime.js"])
        (root / "sw.js").write_bytes(worker(candidate))
        result[key] = evaluate(install.replace("ATTEMPT", str(index)).replace(
            "STATE", json.dumps(expected)).replace("UPDATED", json.dumps(changed)))
    result["corrupt_cache"] = evaluate("""
        const r=await navigator.serviceWorker.ready;
        const cache=await caches.open((await caches.keys()).find(k=>k.startsWith('factory:'+r.scope+':')));
        const old=await cache.match('runtime.js');
        await cache.put('runtime.js',new Response('bad'));
        let refused=false;
        try{await fetch('runtime.js')}catch{refused=true}
        finally{await cache.put('runtime.js',old)}
        return {ok:refused};
    """)
    return result


def chromium(files):
    root = Path(mkdtemp(dir=ROOT))
    url = f"{ORIGIN}/{root.name}/"
    opened = False
    try:
        for name, data in files.items():
            path = root / name
            if not path.resolve().is_relative_to(root):
                raise ValueError("outside preview")
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_bytes(data)
        command("open", url)
        opened = True
        evidence = {"origin": url, "viewports": []}
        for width in (375, 1280):
            command("set", "viewport", str(width), "800")
            row = evaluate(SMOKE)
            if row["width"] != width:
                raise ValueError("viewport not applied")
            evidence["viewports"].append(row)
        evidence["mime"] = evaluate("""
          const types={html:'text/html',js:'javascript',css:'text/css',png:'image/png',
                       webmanifest:'manifest+json'};
          for(const [path,hash] of Object.entries(PATHS)){
            const res=await fetch(path);
            const sum=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await res.arrayBuffer())),
                b=>b.toString(16).padStart(2,'0')).join('');
            if(sum!==hash || !res.ok || !res.headers.get('content-type')?.includes(types[path.split('.').pop()]))
              return {ok:false,path};
          }
          return {ok:true};
        """.replace("PATHS", json.dumps(inventory(files))))
        if "sw.js" in files:
            evidence["lifecycle"] = lifecycle(root, files)
        return evidence
    finally:
        try:
            if opened:
                evaluate("""
                    if(location.href!==URL_HERE)return {ok:false};
                    const r=await navigator.serviceWorker.getRegistration();
                    if(r && r.scope===location.href)await r.unregister();
                    for(const key of await caches.keys())
                      if(key.startsWith('factory:'+location.href+':'))await caches.delete(key);
                    return {ok:true};
                """.replace("URL_HERE", json.dumps(url)))
                command("open", ORIGIN)
        finally:
            rmtree(root)
