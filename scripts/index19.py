"""The contemporary name indexes at the end of K Trub 18, 19 and 20 (child's name -> book page), read independently of the entries:
it tells whether an entry was missed and whether the child's name was read the same way twice."""
import collections,statistics
from common import ROOT,load
from names import ssim,fsim,sur,fore,lev
def lines(vol):
    o=[]; last=''
    for k,r in sorted(load(f'register{vol}.jsonl').items()):
        for x in r:
            if not x.get('v'): continue
            n=x.get('n') or ''; n=last if n in('','[?]') else n; last=n
            for s in x.get('s') or []:
                try: s=int(s)
                except (ValueError,TypeError): continue
                o.append({'n':n,'v':x['v'],'s':s,'f':(x.get('vater') or {}).get(str(s),''),'k':k,'u':s in (x.get('u') or [])})
    return o
def plain(k): p=int(k[11:15]); return 2*p-6 if k[-1]=='l' else 2*p-5
OFF={}
def learn(pages):
    """K Trub 18 and 20: blank openings and slips shift the count, so the offset is the median of the numbers read on the pages around"""
    for v in('18','20'):
        L=[(k,int(s)-plain(k)) for k,s in sorted(pages.items()) if k[7:9]==v and s.isdigit()]; K=sorted(k for k in pages if k[7:9]==v)
        for k in K:
            near=sorted(L,key=lambda x:abs(plain(x[0])-plain(k)))[:5]
            if near: OFF[k]=int(statistics.median_low([o for _,o in near]))
def bookpage(k): return plain(k)+OFF.get(k,0)
def near(a,b,n=2): a,b=a.replace(' ',''),b.replace(' ',''); return max(len(a),len(b))>3 and lev(a,b)<=n
def fnear(a,b): return fsim(a,b) or near(fore(a),fore(b).replace('ou','u')) or near(fore(a).replace('ou','u'),fore(b)) or near(fore(a).replace('ou','u').replace('ph','f'),fore(b).replace('ou','u').replace('ph','f'))
def check(vol,E,kids,father):
    """marks e['ix']=[[family name, forename, level, index page, book page], ...]; returns counts and what stays open"""
    if not (ROOT/f'readings/register{vol}.jsonl').exists(): return {}
    I=lines(vol); al=[[e,k,None] for e in E for k in kids(e)]; P=collections.defaultdict(list); st=collections.Counter(); used=set()
    for y in al: P[bookpage(y[0]['k'])].append(y)
    def take(j,c,level):
        x=I[j]; c=[y for y in c if not y[2]]
        if not c: return
        y=min(c,key=lambda y:(bool(x['f']) and not(father(y[0]) and fsim(father(y[0])['v'],x['f'])),fore(y[1]['v'])!=fore(x['v'])))
        y[2]=level; used.add(j); st[level]+=1; y[0].setdefault('ix',[]).append([x['n'],x['v'],level,x['k'],x['s']])
    same=lambda k,x:ssim(k['n'],x['n']) and fnear(k['v'],x['v'])
    for level,f in(('gleich',lambda k,x:ssim(k['n'],x['n']) and fore(k['v'])==fore(x['v'])),('gleich',same),('nachname',lambda k,x:fnear(k['v'],x['v']) and near(sur(k['n']),sur(x['n']))),('vorname',lambda k,x:ssim(k['n'],x['n']) and bool(set(fore(k['v']).split())&set(fore(x['v']).split()))),('nachname',lambda k,x:fore(k['v'])==fore(x['v']))):
        for j,x in enumerate(I):
            if j not in used: take(j,[y for y in P.get(x['s'],()) if f(y[1],x)],level)
    for j,x in enumerate(I):                               # right name, wrong page: only where it is unambiguous
        if j in used: continue
        c=[y for y in al if not y[2] and same(y[1],x)]
        if len(c)==1 or any(abs(bookpage(y[0]['k'])-x['s'])<=2 for y in c): take(j,sorted(c,key=lambda y:abs(bookpage(y[0]['k'])-x['s']))[:1],'andere_seite')
    miss=[[y[0]['id'],y[1]['v'],y[1]['n'],bookpage(y[0]['k'])] for y in al if not y[2]]; free=[[x['n'],x['v'],x['s'],x['k']] for j,x in enumerate(I) if j not in used]
    return {'taufen':len(E),'kinder':len(al),'zeilen':len(I),**st,'ohne_register':len(miss),'nur_register':len(free),'_miss':miss,'_free':free}
