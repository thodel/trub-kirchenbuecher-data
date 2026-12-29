import json,subprocess,sys,tempfile,threading,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
M=sys.argv[1]; out=Path(sys.argv[2]); J=int(sys.argv[3]); keys=sys.argv[4:] or Path('todo.txt').read_text().split()
P=Path(__import__('os').environ.get('PROMPT','prompt.md')).read_text(); done={json.loads(l)['k'] for l in out.open()} if out.exists() else set()
lock=threading.Lock(); st={'ok':0,'row':0,'usd':0.}; t0=time.time()
def one(k):
    if k in done or st['row']>=5: return
    with tempfile.TemporaryDirectory() as d:
        im=Image.open(f'half/{k}.jpg').convert('L'); W,H=im.size; n=['seite.jpg']
        o=im.copy(); o.thumbnail((1400,1500)); o.save(d+'/seite.jpg',quality=85)
        r=max(2,round(H/W*1.55)); s=min(1.6,1650/W)
        for i in range(r):
            a,b=max(0,int(H*i/r-H*.025)),min(H,int(H*(i+1)/r+H*.025)); t=im.crop((0,a,W,b)); t=t.resize((int(t.width*s),int(t.height*s)),Image.LANCZOS); f=f'teil{i+1}.jpg'; t.save(d+'/'+f,quality=85); n.append(f)
        msg=f"Im Arbeitsordner: seite.jpg ist die ganze Seite (darauf bezieht sich \"box\"); {', '.join(n[1:])} sind vergrösserte Ausschnitte derselben Seite von oben nach unten, sie überlappen um etwa eine Zeile. Öffne alle zusammen mit Read in einem Zug, lies in den Vergrösserungen und antworte direkt mit den JSON Lines."
        t=time.time()
        try:
            p=subprocess.run(['claude','-p','--model',M,'--effort','low','--tools','Read','--allowedTools','Read','--strict-mcp-config','--disable-slash-commands','--setting-sources','','--no-session-persistence','--system-prompt',P,'--output-format','json'],input=msg,capture_output=True,text=True,cwd=d,timeout=900)
            a=json.loads(p.stdout)
            if a.get('is_error') or M not in a.get('modelUsage',{}): raise RuntimeError(str(a.get('result'))[:200])
        except Exception as e:
            with lock: st['row']+=1; print('FAIL',k,repr(e)[:250],flush=True)
            return
    with lock:
        st['row']=0; st['ok']+=1; st['usd']+=a.get('total_cost_usd') or 0
        with out.open('a') as f: f.write(json.dumps({'k':k,'model':M,'raw':a['result'],'usd':a.get('total_cost_usd'),'s':round(time.time()-t)},ensure_ascii=False)+'\n')
        print(k,round(time.time()-t),'s',round(st['usd'],2),'$',st['ok'],flush=True)
with ThreadPoolExecutor(J) as ex: list(ex.map(one,keys))
print('fertig',st,round(time.time()-t0),'s')
