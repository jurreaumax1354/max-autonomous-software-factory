"""Behavioral checks against local review packages in the shared Chromium preview."""
import argparse
import json
from pathlib import Path
from tools.web_browser import command, evaluate

ORIGIN='http://127.0.0.1:8854'
LAYOUT="""return {ok:document.documentElement.scrollWidth<=innerWidth && document.documentElement.lang==='en' && [...document.querySelectorAll('button,input,select')].filter(x=>x.offsetWidth).every(x=>x.offsetHeight>=44),width:innerWidth};"""

def run(output):
    all_results={}
    for name,keys in [('pattern',['pattern-v1','pattern-standard-v2']),('focus',['focus-v1','focus-studio-v2'])]:
        command('open',ORIGIN+'/'+name+'/')
        saved=evaluate('return {ok:true, data:'+json.dumps(keys)+'.map(k=>localStorage.getItem(k))};')['data']
        try:
            evaluate('for(const k of '+json.dumps(keys)+') localStorage.removeItem(k);return {ok:true};')
            if name=='pattern':
                evaluate("localStorage.setItem('pattern-v1',JSON.stringify({'0':3}));return {ok:true};")
            else:
                evaluate("localStorage.setItem('focus-v1',JSON.stringify({minutes:25,left:1500000,end:null,sessions:[{end:1700000000000,minutes:25}]}));return {ok:true};")
            command('reload')
            results=[]
            for width in (375,1280):
                command('set','viewport',str(width),'900')
                results.append(evaluate(LAYOUT))
            command('screenshot',str((output/(name+'.png')).resolve()))
            if name=='pattern':
                results.append(evaluate(r"""
                    const $=id=>document.getElementById(id), tiles=[...document.querySelectorAll('.grid button')];
                    const before=localStorage.getItem('pattern-v1'); if(getComputedStyle(tiles[0],'::before').content === getComputedStyle(tiles[1],'::before').content) return {ok:false,step:'tile shapes'};
                    for(const mode of ['classic','reverse','daily']) {
                      $('mode').value=mode;$('mode').dispatchEvent(new Event('change'));
                      const boards=mode==='daily'?1:12;
                      for(let board=0;board<boards;board++) {
                        for(let i=0;i<9&&!tiles.every(t=>t.disabled);i++){$('hint').click();tiles[Number($('status').textContent.match(/\d/)[0])-1].click();}
                        if(!tiles.every(t=>t.disabled))return {ok:false,mode,board};
                        if(board+1<boards) $('next').click();
                      }
                    }
                    const s=JSON.parse(localStorage.getItem('pattern-standard-v2'));
                    return {ok: s.classic['0']===1 && s.reverse['0']===1 && Object.keys(s.classic).length===12 && Object.keys(s.reverse).length===12 && Object.keys(s.daily).length===1 && localStorage.getItem('pattern-v1')===before,modes:3};
                """))
                command('reload')
                results.append(evaluate("return {ok:document.getElementById('progress').textContent.includes('24 of 24')};"))
            else:
                results.append(evaluate("""
                    const $=id=>document.getElementById(id);const before=localStorage.getItem('focus-v1');
                    if(!$('analytics').textContent.includes('25 minutes'))return {ok:false,step:'migration'};
                    $('workspace-name').value='Research';$('workspace-form').requestSubmit();
                    $('goal-name').value='Finish prototype';$('goal-form').requestSubmit();
                    $('minutes').value='1';$('minutes').dispatchEvent(new Event('change'));$('toggle').click();
                    return {ok:$('goals').textContent.includes('Finish prototype') && localStorage.getItem('focus-v1')===before};
                """))
                command('reload')
                results.append(evaluate("""
                    const real=Date.now;try{Date.now=()=>real()+61000;await new Promise(r=>setTimeout(r,400));
                    return {ok:document.getElementById('analytics').textContent.includes('1 completed sessions')};}finally{Date.now=real;}
                """))
                command('reload')
                results.append(evaluate("""
                    let exported;const orig=URL.createObjectURL,click=HTMLAnchorElement.prototype.click;
                    try{URL.createObjectURL=b=>{exported=b.text();return orig(b)};HTMLAnchorElement.prototype.click=()=>{};document.getElementById('export').click();
                    const data=JSON.parse(await exported);return {ok:data.workspaces.length===2 && data.workspaces[1].sessions.length===1 && data.workspaces[0].sessions.length===1};}
                    finally{URL.createObjectURL=orig;HTMLAnchorElement.prototype.click=click;}
                """))
            results.append(evaluate("""
                const key = NAME === 'focus' ? 'focus-studio-v2' : 'pattern-standard-v2';
                const file = document.getElementById('import'), original=localStorage.getItem(key), before=window.confirm;
                try {
                  window.confirm=()=>true;
                  const bad=new DataTransfer();bad.items.add(new File(['{\"version\":999}'],'bad.json',{type:'application/json'}));
                  file.files=bad.files;file.dispatchEvent(new Event('change'));await new Promise(r=>setTimeout(r,100));
                  if(localStorage.getItem(key)!==original || !document.getElementById('message').textContent) return {ok:false,step:'bad import'};
                  const good=new DataTransfer();good.items.add(new File([original],'good.json',{type:'application/json'}));
                  file.files=good.files;file.dispatchEvent(new Event('change'));await new Promise(r=>setTimeout(r,100));
                  return {ok:localStorage.getItem(key)===original && document.getElementById('message').textContent==='Backup restored.'};
                } finally { window.confirm=before; }
            """.replace('NAME',json.dumps(name))))
            results.append(evaluate("""
                const key=NAME === 'focus' ? 'focus-studio-v2' : 'pattern-standard-v2';
                localStorage.setItem(key,JSON.stringify({version:999})); return {ok:true};
            """.replace('NAME',json.dumps(name))))
            command('reload')
            results.append(evaluate("""
                const key=NAME === 'focus' ? 'focus-studio-v2' : 'pattern-standard-v2';
                return {ok:document.getElementById('app').hidden && JSON.parse(localStorage.getItem(key)).version===999};
            """.replace('NAME',json.dumps(name))))
            if command('errors'):raise ValueError('browser errors')
            all_results[name]=results
        finally:
            evaluate('const keys='+json.dumps(keys)+',vals='+json.dumps(saved)+';keys.forEach((k,i)=>vals[i]===null?localStorage.removeItem(k):localStorage.setItem(k,vals[i]));return {ok:true};')
            command('reload')
    (output/'browser.json').write_text(json.dumps(all_results,indent=2)+'\n')
    print(json.dumps(all_results))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);run(p.parse_args().output)
