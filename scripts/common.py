import json,re,datetime as D
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def rows(raw):
    o=[]
    for l in raw.splitlines():
        l=l.strip().rstrip(',')
        if not l.startswith('{'): continue
        try: o.append(json.loads(l))
        except json.JSONDecodeError:
            try: o.append(json.loads(re.sub(r'\\(?!["\\/bfnrtu])',r'\\\\',l)))
            except json.JSONDecodeError: pass
    return o
def load(name):
    d={}
    for l in (ROOT/'readings'/name).open():
        r=json.loads(l); d[r['k']]=rows(r['raw'])
    return d
def date(s):
    try: return D.date.fromisoformat(s)
    except (ValueError,TypeError): return None
