"""Family genealogies from the persons of the church books -> site/data/genealogy.json. Same file in the repositories of Trub, Kallnach and Luzern.

    python3 scripts/genealogie.py            (after build_data.py)

Two layers. «belegt»: an entry names parent and child, or the build joined the mentions on evidence (build_data.py).
Added here, never written into persons: an adult without baptism is probably the child of a baptism, if
  * forename, surname and father's name fit, the mother's too where known («wahrscheinlich»; father alone: «möglich»),
  * the age fits (16-45 at the first wedding, 16-50 at the first child), the child did not die before, has no other family,
  * and nobody else fits, in either direction. Several such adults, each with a spouse of the same name, are one couple («wahrscheinlich»).
Parents at a baptism are probably the couple of the marriage register if it knows only one with the same four names («wahrscheinlich»).
The rules are tested on adults whose baptism is known from a date: how often it finds the right one, and how often it finds
somebody when the right one is taken away and on baptisms that state the parents' wedding day (result in genealogy.json, shown on the site)."""
import json,collections,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts')); from names import fsim,ssim
S=ROOT/'site/data'; sys.setrecursionlimit(20000)
J=lambda n:json.loads((S/n).read_text())
P={p[0]:p for p in J('persons.json')}; D=J('person.json'); E=J('entries.json')
ID,VN,FN,MN,SEX,BORN,BQ,DIED,Y0,Y1=range(10)
def rel(i,k): return [x[1] for x in D[i]['rel'] if x[0]==k]
def one(i,k): r=rel(i,k); return r[0] if len(set(r))==1 else None
def yr(s): return int(s[:4]) if s[:4].isdigit() and int(s[:4]) else None
roles=lambda i:{(E[v[0]][0],v[1]) for v in D[i]['ev']}
R={i:roles(i) for i in P}
bapt={i for i in P if ('t','kind') in R[i]}
def ynames(i): return P[i][16],P[i][15]                      # forename key, surname key
def first(i):
    """first year as an adult, and the greatest age then"""
    w=[E[v[0]][6] for v in D[i]['ev'] if v[1] in('braut','braeutigam','ehe_reg') and E[v[0]][6]]
    k=[E[v[0]][6] for v in D[i]['ev'] if v[1] in('vater','mutter') and E[v[0]][0]=='t' and E[v[0]][6]]
    return min([(min(w),45)] if w else []+([(min(k),50)] if k else []),default=None)
adult={i:first(i) for i in P}; adult={i:a for i,a in adult.items() if a}
bp={}
for i in bapt:
    y=[E[v[0]][6] for v in D[i]['ev'] if v[1]=='kind' and E[v[0]][6]]; b=yr(P[i][BORN]) or (min(y) if y else None)
    if b and P[i][16] and P[i][15]: bp[i]=b
pool=collections.defaultdict(list)
for i in bp: pool[P[i][15][:2],P[i][SEX]].append(i)
def similar(a,b):
    """same forename and surname in any spelling"""
    return bool(a[0] and b[0] and a[1] and b[1]) and bool(fsim(a[0],b[0])) and bool(ssim(a[1],b[1]))
def parent(i,k):
    q=one(i,k); return ynames(q) if q else None
def cands(y,a,span,mother=True,skip=None):
    n=ynames(y); f=parent(y,'vater'); m=parent(y,'mutter') if mother else None; out=[]
    if not f or not f[0] or not all(n): return None,None
    for b in pool[n[1][:2],P[y][SEX]]:
        if b==skip or not a-span<=bp[b]<=a-16 or not similar(n,ynames(b)): continue
        d=yr(P[b][DIED]);
        if d and d<a: continue
        bf,bm=parent(b,'vater'),parent(b,'mutter')
        if bf and bf[0] and not fsim(f[0],bf[0]): continue
        if not bf: continue
        if m and m[0] and bm and bm[0] and not (fsim(m[0],bm[0]) and (not m[1] or not bm[1] or ssim(m[1],bm[1]))): continue
        out.append(b)
    full=bool(m and m[0] and m[1])
    return out,full
# ---- test on adults whose baptism is known
T={}
for mother,key in((True,'wahrscheinlich'),(False,'möglich')):
    c=collections.Counter()
    for y,(a,span) in adult.items():
        if y not in bp or not parent(y,'vater') or not a-span<=bp[y]<=a-16: continue
        C,full=cands(y,a,span,mother)
        if C is None or (mother and not full): continue
        c['faelle']+=1
        if len(C)==1: c['eindeutig']+=1; c['richtig']+=C==[y]
        if len([b for b in C if b!=y])==1: c['falsch_ohne_richtige']+=1
    T[key]=dict(c)
# ---- apply
want={}
for y,(a,span) in adult.items():
    if y in bapt or P[y][BORN] and P[y][BQ]!='alter': continue
    C,full=cands(y,a,span)
    if not C: continue
    if P[y][BQ]=='alter' and yr(P[y][BORN]): C=[b for b in C if abs(bp[b]-yr(P[y][BORN]))<=2]
    if len(C)!=1: continue
    want[y]=(C[0],'wahrscheinlich' if full and parent(C[0],'mutter') and parent(C[0],'mutter')[0] else 'möglich')
claim=collections.defaultdict(list)
for y,(b,g) in want.items(): claim[b].append(y)
def spouses(i): return [ynames(q) for q in rel(i,'partner')]
same={}
for b,Y in claim.items():
    sp=[spouses(i) for i in ([b] if b in adult else [])+Y]
    if len(sp)==1: same[Y[0]]=[b,want[Y[0]][1],'n']
    elif all(any(similar(x,z) for x in sp[0] for z in s) for s in sp[1:]):      # several mentions, each with a spouse of the same name: one couple
        for y in Y: same[y]=[b,'wahrscheinlich','p']
# couples the build calls possible: the register knows one wedding only with the four names of the parents at a baptism
ml={x:m[0] for x,d in D.items() for m in d.get('ml',[])[:1] if len(d['ml'])==1 and ';' not in m[2] and m[0] in P}
def nm(e,ro): return next((ynames(x[0]) for x in e[13] if x[1]==ro and x[0] in P),None)
W=collections.defaultdict(list); c=collections.Counter()
for e in E.values():
    if e[0]=='e' and e[6]:
        a,b=nm(e,'braeutigam'),nm(e,'braut')
        if a and b and all(a+b): W[a[1][:2]].append((e[6],e[5],a,b))
for e in E.values():                                    # test: baptisms that state the parents' wedding day
    if e[0]!='t' or not e[6] or len(e[16][1] or '')<10: continue
    f,m=nm(e,'vater'),nm(e,'mutter')
    if not f or not m or not all(f+m): continue
    C={x[1]:x for x in W[f[1][:2]] if -1<=e[6]-x[0]<=25 and similar(f,x[2]) and similar(m,x[3])}
    c['faelle']+=1
    if len(C)==1: x=[*C.values()][0]; c['eindeutig']+=1; c['richtig']+=abs(x[0]-int(e[16][1][:4]))<=1
T['paar']=dict(c)
for x,y in ml.items():
    if x not in same and x not in bapt and not rel(x,'vater') and not (P[x][BORN] and P[y][BORN] and P[x][BORN][:4]!=P[y][BORN][:4]): same[x]=[y,'wahrscheinlich','m']
# ---- forest: every person hangs on the same person found earlier, else on the father, else on the mother
up={}
for i in P:
    if i in same: up[i]=(same[i][0],same[i][1],same[i][2])
    else:
        v,m=(q if q and P[q][VN].strip(' ?[].') else None for q in(one(i,'vater'),one(i,'mutter')))      # a parent without forename is nobody one could follow
        if v or m: up[i]=(v or m,'belegt','v' if v else 'u')
for i in list(up):                                     # no circles through added links
    seen,j={i},i
    while j in up:
        j=up[j][0]
        if j in seen:
            for z in seen:
                if z in same and z in up: q=one(z,'vater') or one(z,'mutter'); up[z]=(q,'belegt','v') if q else None; same.pop(z)
                if up.get(z,0) is None: del up[z]
            break
        seen.add(j)
# ---- impossible ages: an added link goes first, then the link to the parent itself
def chain(i):
    """the mentions taken for one person, from i upwards"""
    r=[i]
    while r[-1] in up and up[r[-1]][2] in 'nmp': r.append(up[r[-1]][0])
    return r
def own(i):
    """entries that say when i was born"""
    return yr(P[i][BORN])
def fits(par,child,how):
    b,c,d=own(par),own(child),yr(P[par][DIED])
    return not(c and (b and not 15<=c-b<=(75 if how=='v' else 52) or d and c>d+1))
cut=collections.Counter()
for i in list(up):
    if i not in up or up[i][2] in 'nmp': continue
    q,g,w=up[i]
    for z in chain(q)[1:]:
        if not fits(z,i,w):
            x=next(x for x in chain(q) if up.get(x,('',))[0]==z); v=one(x,'vater') or one(x,'mutter'); same.pop(x,None); cut['ergänzt']+=1
            if v and P[v][VN].strip(' ?[].'): up[x]=(v,'belegt','v' if one(x,'vater') else 'u')
            else: del up[x]
            break
    if not fits(q,i,w): del up[i]; cut['belegt']+=1
kids=collections.defaultdict(list)
for i,(q,g,w) in up.items(): kids[q].append(i)
def depth(i): return max((depth(k)+(up[k][2] not in 'nmp') for k in kids[i]),default=1 if False else 0)
def tree(i):
    yield i
    for k in kids[i]: yield from tree(k)
roots=[]; keep={}
for i in P:
    if i in up or not kids[i]: continue
    g=depth(i)+1
    if g<3: continue
    t=list(tree(i)); ys=[y for k in t for y in(yr(P[k][BORN]),yr(P[k][DIED]),P[k][Y0],P[k][Y1]) if y]
    add=collections.Counter(up[k][1] for k in t if k in up)
    roots.append([i,P[i][15],P[i][FN],len([k for k in t if k not in same]),g,min(ys,default=0),max(ys,default=0),add['wahrscheinlich'],add['möglich']])
    for k in t:
        keep[k]=up.get(k)
roots.sort(key=lambda r:(-r[4],-r[3]))
# without the added layer, for comparison
def plain(i,seen=()): q=one(i,'vater') or one(i,'mutter'); return 1 if not q or q in seen else 1+plain(q,(*seen,i))
doc=collections.Counter(plain(i) for i in P)
out={'roots':roots,'up':{k:v for k,v in keep.items() if v},'test':T,'stat':{'geschnitten':dict(cut),'stammbaeume':len(roots),'personen':sum(r[3] for r in roots),'generationen':dict(sorted(collections.Counter(r[4] for r in roots).items())),
  'ergaenzt':dict(collections.Counter(v[1]+'/'+v[2] for v in keep.values() if v and v[1]!='belegt')),'belegt_generationen':dict(sorted(doc.items()))}}
(S/'genealogy.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
print(ROOT.name.split('-')[0],json.dumps({'test':T,**out['stat']},ensure_ascii=False)); print(roots[:3])
