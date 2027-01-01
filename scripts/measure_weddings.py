"""How reliable are K Trub 26/27? Independent evidence from the other books, and impossible lives among the joined persons."""
import json,collections
from common import ROOT,date
from names import fsim,ssim,sur
D=lambda n:json.load((ROOT/'site/data'/n).open()); E,X,P=D('entries.json'),D('person.json'),{r[0]:r for r in D('persons.json')}
def who(k,r):
    i=next((q for q,x in E[k][13] if x==r),None); v=i and next((v for v in X[i]['ev'] if v[0]==k and v[1]==r),None)
    return (i,v[2].split(' (verh')[0]) if v else (None,'')
def split(n): return ' '.join(n.split()[:-1]),n.split()[-1] if n.split() else ''
W=collections.defaultdict(list)
for k,e in E.items():
    if e[0]=='e' and e[1] in(26,27):
        g,b=who(k,'braeutigam'),who(k,'braut'); W[sur(split(g[1])[1]),sur(split(b[1])[1])].append((k,g,b))
c=collections.Counter(); ex=[]
for k,e in E.items():
    if e[0]!='t' or e[1] not in(18,19,20) or not e[16][1] or e[16][1]<'1853-01-20': continue
    f,m=who(k,'vater'),who(k,'mutter'); c['taufen mit trautag']+=1
    H=[w for w in W.get((sur(split(f[1])[1]),sur(split(m[1])[1])),()) if fsim(split(f[1])[0],split(w[1][1])[0]) and fsim(split(m[1])[0],split(w[2][1])[0])]
    if not H: c['paar nicht in 26/27']+=1; continue
    a=date(e[16][1]); dd=sorted((abs((a-date(E[w[0]][5])).days),w) for w in H if date(E[w[0]][5]))
    if not dd: continue
    d,w=dd[0]; c['gleicher tag' if d==0 else 'bis 31 tage' if d<=31 else 'gleiches jahr' if E[w[0]][5][:4]==e[16][1][:4] else 'anderes datum']+=1; c['zusammengefuehrt']+=w[1][0]==f[0]
    if d==0 and w[1][0]!=f[0]: c['gleicher tag, nicht zusammen']+=1
    if d and len(ex)<14: ex.append((k,w[0],e[16][1],E[w[0]][5],f[1],m[1]))
print(c); print(*ex,sep='\n')
# impossible lives
n=collections.Counter(); bad=[]
for i,x in X.items():
    ev=x['ev']; wed=[E[v[0]] for v in ev if v[1] in('braeutigam','braut')]; b=date(P[i][5])
    if len({v[0] for v in ev if v[1] in('braeutigam','braut')})>1: n['mehrfach getraut']+=1; bad.append(('2x',i,P[i][1:3],[(v[0],E[v[0]][5]) for v in ev if v[1] in('braeutigam','braut')]))
    kids=[date(E[v[0]][5]) for v in ev if v[1] in('vater','mutter') and E[v[0]][0]=='t']
    for w in wed:
        d=date(w[5])
        if d and b and not 15<=(d-b).days/365.25<=85: n['alter bei trauung']+=1; bad.append(('alter',i,P[i][1:3],str(b),w[5]))
    for q in kids:
        if q and b and not 14<=(q-b).days/365.25<=(75 if P[i][4]=='m' else 52): n['alter bei kind']+=1; bad.append(('kind',i,P[i][1:3],str(b),str(q)))
print(n); print(*bad[:45],sep='\n')
