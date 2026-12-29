"""Couples from the contemporary name index of the marriage registers (K Trub 25-27, 1835-1875).
Every couple is listed twice, under each family name: two independent lines that check each other."""
import re,collections
from common import load
from names import ssim,fsim
def lines():
    R=[]
    for k,r in load('register.jsonl').items():
        for i,x in enumerate(r):
            s=re.match(r'\d+',str(x.get('s') or ''))
            if x.get('n') and x.get('v') and s: R.append({**x,'k':k,'vol':int(k[7:9]),'s':int(s[0]),'i':i})
    return R
def couples():
    by=collections.defaultdict(list)
    for x in lines(): by[x['vol'],x['s']].append(x)
    C=[];st=collections.Counter()
    for (v,s),L in sorted(by.items()):
        used=set()
        for i,x in enumerate(L):
            if i in used: continue
            used.add(i); a=(x['v'],x['n']);b=(x.get('pv') or '',x.get('pn') or ''); best=None
            for j,y in enumerate(L):
                if j in used: continue
                c=(y.get('pv') or '',y.get('pn') or ''); e=(y['v'],y['n'])
                sc=ssim(a[1],c[1])+ssim(b[1],e[1])+fsim(a[0],c[0])+fsim(b[0],e[0])
                if sc>=3 and (best is None or sc>best[0]): best=(sc,j)
            if best:
                y=L[best[1]]; used.add(best[1]); st[v,'doppelt']+=1; st[v,'vier']+=best[0]==4
                st[v,'gleich']+=(a==(y.get('pv'),y.get('pn')) and b==(y['v'],y['n']))
            else: st[v,'gleichname' if ssim(a[1],b[1]) else 'einfach']+=1
            C.append({'vol':v,'s':s,'a':a,'b':b,'L':[(x['k'],x['i'])]+([(L[best[1]]['k'],L[best[1]]['i'])] if best else []),'u':bool(x.get('u')),'z':x.get('z')})
    return C,st
