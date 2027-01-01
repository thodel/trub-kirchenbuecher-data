"""Would «both names agree and the pair of family names is rare» be enough to join two couples? Measured where the
fathers are named in both entries, by how many couples of the marriage index 1835-1875 share the pair of family names."""
import json,collections,itertools
from common import ROOT
from names import fore,sur,fsim
from registers import couples
E,X=[json.load((ROOT/'site/data'/n).open()) for n in('entries.json','person.json')]
N=collections.defaultdict(set)
for c in couples()[0]:
    a,b=c['a'],c['b']; f=(sur(a[1]),sur(b[1])); k=(fore(a[0]),fore(b[0]))
    for p,q in((f,k),(f[::-1],k[::-1])): N[p].add((c['vol'],c['s'],*sorted(k)))
def who(k,r):
    i=next((q for q,x in E[k][13] if x==r),None); v=i and next((v for v in X[i]['ev'] if v[0]==k and v[1]==r),None)
    return v[2].split(' (verh')[0].split() if v else []
M=collections.defaultdict(list)
for k,e in E.items():
    L=[('vater','mutter','grossvater_v','grossvater_m')] if e[0] in 'td' else [('braeutigam','braut','vater_braeutigam','vater_braut')] if e[0]=='e' and e[1] in(26,27) else []
    for a,b,c,d in L:
        f,m=who(k,a),who(k,b)
        if len(f)>1 and len(m)>1 and e[6]>=1835: M[sur(f[-1]),sur(m[-1]),fore(' '.join(f[:-1])),fore(' '.join(m[:-1]))].append((k,e[6],' '.join(who(k,c)[:-1]),' '.join(who(k,d)[:-1]),e[0]))
R=collections.defaultdict(collections.Counter); ex=[]
for (a,b,*_),L in M.items():
    n=len(N[a,b]); q='0' if n==0 else '1' if n==1 else '2' if n==2 else '3-5' if n<6 else '6+'
    for x,y in itertools.combinations(L,2):
        if abs(x[1]-y[1])>25 or x[4]==y[4]=='e': continue
        for i in(2,3):
            if x[i] and y[i]: ok=fsim(x[i],y[i]); R[q][ok]+=1
            else: continue
            if not ok and n<=1: ex.append((n,a,b,_,x,y))
for q in sorted(R): print(q,dict(R[q]),round(100*R[q][True]/sum(R[q].values()),1),'%')
print(*ex[:25],sep='\n')
