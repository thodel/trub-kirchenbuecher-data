"""Candidates in Vernetzte Schweiz (address books 1862-1914, phone books 1880-1914) for persons of the Trub church books.

usage: link_vs.py <checkout of vernetzte-schweiz>  ->  links/vernetzte_schweiz.json
Grades, never a merge:
  sicher          both family names and the forename of a couple agree, the address book gives Trub as place of origin,
                  and the marriage entry (or the baptism of a child) places the couple in that town
  wahrscheinlich  the same without the residence
  möglich         both family names and a forename agree, no origin given, the pair of names is rare on both sides,
                  at most 45 years after the wedding;
                  or (phone book, Trub) family name, forename and farm agree
"""
import csv,gzip,json,re,sys,collections
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from common import ROOT
from names import sur,fsim,fore,base,ssim
VS=sys.argv[1]
sur,fore=lru_cache(None)(sur),lru_cache(None)(fore)
fsim,ssim=lru_cache(200000)(fsim),lru_cache(200000)(ssim)
TRUB=re.compile(r'\bTr[uü]e?b\b|Trubschach|Laupersw[iy]l ?-?[Vv4]',re.I)
KEEP='id city volume surname alliance_name maiden_name forename civil_status occupation origin street building_no text municipality'.split()
def book(a):
    c,keys=a; o=[]
    with gzip.open(f'{VS}/data/norm/ab_entries/{c}.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            if r['entry_type']=='person' and r['surname'] and (r['alliance_name'] or r['maiden_name']) and (TRUB.search(r['origin']) or (sur(r['surname']),sur(r['alliance_name'] or r['maiden_name'])) in keys): o.append({k:r[k] for k in KEEP if r[k]})
    return o
if __name__=='__main__':
    I={r[0]:r for r in json.load((ROOT/'site/data/persons.json').open())}; P=json.load((ROOT/'site/data/person.json').open()); E=json.load((ROOT/'site/data/entries.json').open())
    pairs=collections.defaultdict(list); seen=set()
    for i,p in P.items():
        for x,b,ev in p['rel']:
            if x!='partner' or (b,i) in seen: continue
            # own: entries in which the two themselves marry; in the others they are parents, of a child baptised or of a spouse
            seen.add((i,b)); own={v[0] for v in p['ev'] if v[1] in('braeutigam','braut','ehe_reg')}
            ws=[int(E[e][16][1][:4]) if E[e][0]=='t' and E[e][16][1] else E[e][6] for e in ev if e in own or E[e][0]=='t' and E[e][16][1]]; wed=bool(ws)
            y=min(ws or [E[e][6]-(18 if E[e][0]=='e' else 0) for e in ev if E[e][6]] or [0])
            if y<1800: continue
            a,c=I[i],I[b]
            if a[2] and c[2]: 
                for h,w in((i,b),(b,i)): pairs[sur(I[h][2]),sur(I[w][2])].append((h,w,y,ev,wed))
    with ProcessPoolExecutor(6) as ex: A=[r for o in ex.map(book,[(c,frozenset(pairs)) for c in('zuerich','basel','bern','lausanne','aarau','baden')]) for r in o]
    vs=collections.defaultdict(set)                    # how many differently named people carry this pair of names
    for r in A:
        al=r.get('alliance_name') or r.get('maiden_name')
        if al: vs[sur(r['surname']),sur(al)].add((r['city'],fore(r.get('forename','')).split(' ')[0][:1]))
    L=[]
    @lru_cache(None)
    def near(k): return [x for q,v in pairs.items() if ssim(q[0],k[0]) and ssim(q[1],k[1]) for x in v]
    sh=lambda x,z:bool(set(fore(x).split())&set(fore(z).split()))
    @lru_cache(None)
    def distinct(k):
        """couples of these two family names; one that stands there twice because nothing proved it the same counts once"""
        D=[]
        for h,w in sorted({(a,b) for a,b,*_ in pairs[k]}):
            if not any(sh(I[h][1],I[x][1]) and sh(I[w][1],I[y][1]) and not any(I[a][13] and I[b][13] and not fsim(I[a][13],I[b][13]) for a,b in((h,x),(w,y))) for x,y in D): D.append((h,w))
        return len(D)
    print('Einlesen fertig',len(A),flush=True)
    for r in A:
        al=r.get('alliance_name') or r.get('maiden_name'); o=r.get('origin',''); tr=bool(TRUB.search(o)); y=int(r['volume'][:4])
        if not al: continue
        k=(sur(r['surname']),sur(al)); H=pairs.get(k,[])
        if not H and tr: H=near(k)
        for h,w,ym,ev,wed in H:
            if not ym<=y+1 or y-ym>60: continue
            fn=r.get('forename',''); who=None
            if fn and fsim(fn,I[h][1]): who=h
            elif fn and fsim(fn,I[w][1]): who=w
            elif re.match(r'^[A-Z][a-z]{0,6}\.',fn) and tr: 
                q=base(fn.split('.')[0]); who=h if any(z.startswith(q) for z in base(I[h][1]).split()) else w if any(z.startswith(q) for z in base(I[w][1]).split()) else None
            elif not fn and tr and r.get('maiden_name'): who=w
            if not who: continue
            txt=' '.join(E[e][9] if E[e][0]!='t' and E[e][1] not in(26,27) else ' '.join([E[e][16][0] if E[e][0]=='t' or any(v[0]==e and v[1]=='braeutigam' or v[0]==e and v[1]=='braut' for v in P[h]['ev']) else '']+[v[4] for z in(h,w) for v in P[z]['ev'] if v[0]==e]) for e in ev); city={'zuerich':'z[üu]rich'}.get(r['city'],r['city']); atcity=bool(re.search(rf'(?<!Ct )(?<!Kt )(?<!C )(?<!C\. )(?<!Ct\. )(?<!Kt\. )(?<!Canton )(?<!Kanton )\b{city}(?:-?stadt)?\b(?![ -]*land)',txt,re.I))      # the town, not «Ct. Bern» or Baselland
            src='Eherodel' if wed and any(E[e][0]=='e' for e in ev) else 'Taufrodel'
            if tr: g='sicher' if atcity else 'wahrscheinlich'
            elif o or k[0]==k[1] or y-ym>45 or len(vs[k])>1 or distinct(k)>1: continue
            else: g='möglich'
            why=[f"Familiennamen beider Eheleute ({I[h][2]}–{I[w][2]})"]+(['Vorname'] if fn else [])+([f"Heimatort im Adressbuch «{o}»"] if tr else ['Heimatort im Adressbuch nicht genannt'])+([f"{src} nennt {r['municipality']} als "+('Wohn- oder Trauort' if src=='Eherodel' else 'Wohn- oder Taufort')] if atcity else [])
            L.append({'p':who,'g':g,'r':r['id'],'y':y,'m':r['municipality'],'t':r['text'],'why':why,'q':'ab','ev':ev[0],'ym':ym,'h':wed})
    # one entity per person: best grade; phone books in Trub
    F=collections.defaultdict(list)
    FARM=lambda s:{x for x in base(s).split() if len(x)>4 and x not in('trub','langnau','landwirt','lehrer','vorder','hinter','unter','oberer','unterer','ausser','trubschachen')}
    for i,p in P.items():
        ys=[E[v[0]][6] for v in p['ev']]
        if max(ys)>=1855:
            for v in p['ev']:
                if v[4]: F[sur(I[i][2])].append((i,FARM(v[4]),v))
            if any(v[1]=='kind' for v in p['ev']):
                for v in p['ev']:
                    for e2 in [E[v[0]]]:
                        for q,r2 in e2[13]:
                            if r2=='vater':
                                for z in P[q]['ev']:
                                    if z[0]==v[0] and z[4]: F[sur(I[i][2])].append((i,FARM(z[4]),v))
    with gzip.open(f'{VS}/data/norm/ptt_entries.csv.gz','rt') as f:
        for r in csv.DictReader(f):
            if r['municipality_1914']!='Trub' or r['entity_type']!='person': continue
            y=int(r['year']); txt=' '.join(x for x in(r['name1'],r['name2'],r['supplement'],r['street']) if x); fm=FARM(txt); nam=r['name2'] or r['forename'] or r['initials'] or ''
            for i,fa,v in F.get(sur(r['surname'] or r['name1']),()):
                if not fm&fa: continue
                q=base(nam).split(); vor=base(I[i][1]).split()
                ok=bool(q) and (fsim(nam.split(' ')[0].rstrip('.'),I[i][1]) or any(z.startswith(q[0]) for z in vor) or {'fritz':'friedrich','gottfr':'gottfried'}.get(q[0],'-') in vor)
                b=I[i][5][:4]
                if ok and b and 18<=y-int(b)<=80: L.append({'p':i,'g':'möglich','r':r['id'],'y':y,'m':'Trub','t':txt,'why':['Familienname, Vorname und Hof ('+', '.join(sorted(x.capitalize() for x in fm&fa))+')'],'q':'ptt','ev':v[0],'ym':int(b)})
    ids={x['r'] for x in L}; ent={}
    with gzip.open(f'{VS}/links/entities.csv.gz','rt') as f:
        for l in f:
            a=l.split(',',2)
            if a[0].strip('"') in ids: ent[a[0].strip('"')]=a[1]
    G={}
    rank={'sicher':0,'wahrscheinlich':1,'möglich':2}
    for x in L:
        x['e']=ent.get(x['r'],''); k=(x['p'],x['e'] or x['r']); c=G.setdefault(k,{'p':x['p'],'e':x['e'],'g':x['g'],'why':x['why'],'m':x['m'],'q':x['q'],'ev':x['ev'],'ym':x['ym'],'h':x.get('h',False),'r':[]})
        if rank[x['g']]<rank[c['g']]: c['g'],c['why']=x['g'],x['why']
        c['r'].append([x['y'],x['r'],x['t']])
    # several couples of the same names claim one entity: the better evidence wins; on a tie nobody is «wahrscheinlich»
    Q=collections.defaultdict(list)
    for (p,e),x in G.items():
        if x['q']=='ab': Q[e].append(x)
    for e,V in Q.items():
        b=min(rank[x['g']] for x in V); B=[x for x in V if rank[x['g']]==b]
        for x in V:
            if rank[x['g']]>b and any(ssim(I[x['p']][2],I[z['p']][2]) and fsim(I[x['p']][1],I[z['p']][1]) for z in B): del G[x['p'],e]
        same=lambda x,z:ssim(I[x['p']][2],I[z['p']][2]) and fsim(I[x['p']][1],I[z['p']][1])
        other=lambda x,z:x['h'] and z['h'] and x['ym']!=z['ym'] or I[x['p']][13] and I[z['p']][13] and not fsim(I[x['p']][13],I[z['p']][13])      # two weddings or two fathers
        for x in B:
            if x['g']=='möglich':
                if any(z is not x and same(x,z) and not other(x,z) and (z['h'],len(P[z['p']]['ev']),z['p'])>(x['h'],len(P[x['p']]['ev']),x['p']) for z in B): del G[x['p'],e]
                continue
            if any(z is not x and same(x,z) and other(x,z) for z in B): x['why']=x['why']+['mehrere Paare dieses Namens in den Rodeln']; x['tie']=1
            elif any(z is not x and same(x,z) and (z['h'],len(P[z['p']]['ev']),z['p'])>(x['h'],len(P[x['p']]['ev']),x['p']) for z in B): del G[x['p'],e]      # probably the same couple, not joined: keep the better documented one
        for x in B:
            if x.pop('tie',0): x['g']='möglich'
    out=sorted(G.values(),key=lambda x:(rank[x['g']],x['m'],x['p']))
    for x in out: x['r'].sort()
    (ROOT/'links/vernetzte_schweiz.json').write_text(json.dumps(out,ensure_ascii=False,indent=1))
    print(len(A),len(out),collections.Counter((x['g'],x['m']) for x in out))
    for x in out:
        if x['g']!='möglich' or x['q']=='ptt': print(x['g'],x['e'],I[x['p']][1:3],x['ym'],'|',x['r'][0][0],x['r'][0][2][:100],'|',x['why'][-1])
    print()
    for x in [x for x in out if x['g']=='möglich' and x['q']=='ab'][:45]: print(I[x['p']][1:3],x['ym'],'|',x['r'][0][0],x['r'][0][2][:100])
