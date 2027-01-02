"""readings/ -> site/data/: entries, persons (merged only on named evidence), families, places, checks."""
import json,re,collections,calendar,datetime as D
from common import ROOT,load,date
from names import fore,sur,fsim,ssim,base,lev
from spouse import spouses
from registers import couples
import index19
VOL={1:('Taufrodel','1588–1618'),2:('Taufrodel','1619–1639'),3:('Taufrodel','17. Jh.'),4:('Taufrodel','17. Jh.'),5:('Taufrodel','18. Jh.'),7:('Taufrodel','18. Jh.'),8:('Taufrodel','18. Jh.'),9:('Taufrodel','ab 1809'),10:('Taufrodel','1819–1835'),11:('Taufrodel','1836–1873'),12:('Taufrodel','1873–1875'),
 13:('Taufrodel der Auswärtigen','18. Jh.'),14:('Taufrodel der Auswärtigen','bis 1823'),15:('Taufrodel der Auswärtigen','19. Jh.'),16:('Taufrodel der Auswärtigen','ab 1824'),18:('Taufrodel der Auswärtigen','1842–1852'),19:('Taufrodel der Auswärtigen','1853–1865'),20:('Taufrodel der Auswärtigen','1865–1875'),
 21:('Eherodel','17. Jh.'),22:('Eherodel','18. Jh.'),23:('Eherodel','bis 1820'),24:('Eherodel','ab 1820'),25:('Eherodel','1835–1852'),26:('Eherodel','1853–1864'),27:('Eherodel','1865–1875'),
 28:('Totenrodel','18. Jh.'),29:('Totenrodel','bis 1835'),30:('Totenrodel','bis 1863'),31:('Totenrodel','1864–1875'),32:('Täuferbuch','ab 1811')}
AUSW={18,19,20}                                            # baptisms elsewhere, read in full
TYP={'taufe':'t','ehe':'e','tod':'d','familie':'f'}
H=json.load((ROOT/'readings/halves.json').open())
SKIP={'K_Trub_11_p0008_l','K_Trub_11_p0008_r'}            # same opening filmed twice; p0009 is kept
W=lambda p,*k:next((p[x] for x in k if p.get(x)),'')
def clean(s): return re.sub(r'\s+',' ',s or '').strip(' ,;')
def bookpage(k):
    """page number in the book from the image; in K Trub 26 a blank opening at image 136/137 is not counted"""
    return index19.bookpage(k)-(2 if k[7:9]=='26' and int(k[11:15])>=137 else 0)
# ---------- entries ----------
raw=load('eintraege_opus.jsonl'); E=[]; pageyear={}
index19.learn({k:re.sub(r'\D','',str(next((x.get('seitenzahl') for x in r if x.get('typ')=='seite'),'') or '')) for k,r in raw.items()})
for k in sorted(raw):
    seite=next((x for x in raw[k] if x.get('typ')=='seite'),{}); pageyear[k]=seite.get('jahr')
    if k in SKIP: continue
    n=0
    for i,e in enumerate(raw[k]):
        if e.get('typ') not in TYP: continue
        iso=e.get('iso') or '0000-00-00'; y=int(iso[:4]) if iso[:4].isdigit() else 0
        yq=''
        if not y and seite.get('jahr'): y=int(seite['jahr']); yq='seite'
        if y and seite.get('jahr') and abs(y-int(seite['jahr']))>2 and k[7:9] not in('13','14','15','16','32'): yq='pruefen'
        if k[7:9] in('18','19','20'):
            if yq=='pruefen' and date(e.get('gemeldet') or ''): yq=''                 # reported years after the baptism
            z=next((p for p in e.get('personen') or [] if p.get('rolle')=='kind'),{}); tf,gb,gs,ge,co=[date(v or '') for v in(iso,z.get('geb'),z.get('gest'),e.get('gemeldet'),e.get('cop'))]
            if any(a and b and a>b for a,b in((gb,tf),(gb,gs),(tf,ge),(gb,ge),(co,ge))): yq='datum'
            kn={p.get('nachname') for p in e.get('personen') or [] if p.get('rolle')=='kind'}
            if kn&{'Blumer','Blumier'}:                                             # checked against the images: Blunier, as in the index
                for p in e['personen']:
                    if p.get('nachname') in('Blumer','Blumier'): p['nachname']='Blunier'
            if k=='K_Trub_18_p0183_l':                                              # checked against the image: Waßmer, not Weimann
                e['text']=e.get('text','').replace('Elisabeth Weimann','Elisabeth Waßmer'); e['unsicher']=['Waßmer' if u=='Weimann' else u for u in e.get('unsicher') or []]
                for p in e['personen']:
                    if p.get('nachname')=='Weimann': p['nachname']='Waßmer'
        ehe=k[7:9] in('26','27') and e['typ']=='ehe'; vk=e.get('verk') if date(e.get('verk') or '') else ''
        if ehe:
            a,b=date(vk),date(iso); g=[date(p.get(q) or '') for p in e.get('personen') or [] if p.get('rolle') in('braeutigam','braut') for q in('get','geb')]
            if b and yq=='pruefen' and y<int(seite['jahr']): yq='nachtrag'                # contracted abroad years before, entered later
            elif yq not in('pruefen','nachtrag') and (a and b and not 0<=(b-a).days<=400 or b and any(x and not 15<=(b-x).days/365.25<=90 for x in g)): yq='datum'
        ps=[p for p in e.get('personen') or [] if p.get('vorname') or p.get('nachname')]
        E.append({'id':f"{k[7:9]}-{k[11:15]}{k[-1]}-{i}",'k':k,'t':TYP[e['typ']],'vol':int(k[7:9]),'nr':str(e.get('nr') or ''),'d':clean(e.get('datum')),'iso':iso if y and iso[:4]!='0000' else (f'{y}{iso[4:]}' if y else ''),'y':y,'yq':yq,'x':e.get('text',''),'a':e.get('alter'),'box':e.get('box'),'u':e.get('unsicher') or [],'ps':ps,'s':str(bookpage(k)) if k[7:9] in('18','19','20','26','27') else clean(str(seite.get('seitenzahl') or '')),'ort':clean(e.get('trauort') if ehe else e.get('ort')),'verk':vk,'nv':bool(e.get('nur_verkuendet')) or ehe and not e.get('trauort'),'cop':e['cop'] if date(e.get('cop') or '') else '','wie':str(e.get('wie') or ''),'geb':e.get('art')=='geburt','bem':clean(e.get('bemerkung')),'str':bool(e.get('gestrichen'))})
        n+=1
# «die Gleichen wie bei N° 362»: the parents are taken over from that entry of the same year
REFN=collections.Counter()
for i,e in enumerate(E):
    w=re.sub(r'\D','',e['wie'])
    if not w or any(p.get('rolle') in('vater','mutter') for p in e['ps']): continue
    src=next((x for x in E[i-1:max(-1,i-80):-1] if x['vol']==e['vol'] and x['nr']==w),None) if i else None
    REFN['gefunden' if src else 'offen']+=1
    if src:
        L=[dict(p) for p in src['ps'] if p.get('rolle') in('vater','mutter','grossvater_v','grossvater_m')]; f=next((p for p in L if p['rolle']=='vater'),{})
        for p in e['ps']:
            if p.get('rolle')=='kind' and not p.get('nachname') and f.get('nachname'): p['nachname']=f['nachname']
        e['ps']+=L
print('wie bei',dict(REFN))
# ---------- mentions ----------
M=[]
def mention(e,p,i):
    r=p.get('rolle','andere'); m={'e':e['id'],'r':r,'v':clean(p.get('vorname')),'n':clean(W(p,'ledigname','nachname')),'m':clean(p.get('nachname')) if p.get('ledigname') and p.get('ledigname')!=p.get('nachname') else '','o':clean(p.get('von')),'w':clean(p.get('wohnort')),'st':clean(p.get('stand')),'vw':clean(p.get('verwandt')),'g':p.get('geb') if date(p.get('geb') or '') else '','y':e['y'],'t':e['t'],'i':i}
    if re.fullmatch(r'(u\.? ?zu )?(all)?hier(iger)?|von hier',m['o'],re.I): m['o']='Trub'      # the text keeps «v. hier»
    if e['vol']==19 and not m['o'] and r in('vater','kind','grossvater_v') and m['n']: m['o']='Trub'      # p. II: only citizens of Trub are entered, hence not repeated
    if r in('braeutigam','braut'):
        m['gt']=p.get('get') if date(p.get('get') or '') else ''; m['g']=m['g'] or m['gt']; m['gp']=clean(p.get('taufort'))
    if r=='kind' and date(p.get('gest') or ''): m['gst']=p['gest']
    m['id']=f"{e['id']}-{i}"; M.append(m); return m
BY={}
for e in E:
    e['ms']=[mention(e,p,i) for i,p in enumerate(e['ps'])]; BY[e['id']]=e
def role(e,r): return next((m for m in e['ms'] if m['r']==r),None)
def yearsback(d0,a):
    if not d0 or not a: return None
    try: j,m,t=[int(x or 0) for x in a]
    except (ValueError,TypeError): return None
    if not(j or m or t): return None
    y=d0.year-j; mo=d0.month-m
    while mo<1: mo+=12;y-=1
    if y<1500: return None
    return D.date(y,mo,min(d0.day,calendar.monthrange(y,mo)[1]))-D.timedelta(t)
for e in E:
    if e['t']=='e':
        s=spouses(e['x']); g=[role(e,'braeutigam'),role(e,'braut')]
        if len(s)==2 and all(g):
            for (pl,iso),m in zip(s,g): m['g']=m['g'] or iso; m['gp']=m.get('gp') or pl
    if e['t']=='d':
        q=yearsback(date(e['iso']),e['a']); m=role(e,'verstorben')
        if q and m: m['gb']=q.isoformat()
# ---------- merging (union-find, every union keeps its reason) ----------
U={m['id']:m['id'] for m in M}; WHY=[]
def find(a):
    while U[a]!=a: U[a]=U[U[a]]; a=U[a]
    return a
PA={'vater':[('kind','vater'),('verstorben','vater'),('vater','grossvater_v'),('mutter','grossvater_m'),('braeutigam','vater_braeutigam'),('braut','vater_braut')],
    'mutter':[('kind','mutter'),('verstorben','mutter'),('braeutigam','mutter_braeutigam'),('braut','mutter_braut')]}
KNOWN=collections.defaultdict(dict)                        # root -> its father and mother, as far as an entry names them
for e in E:
    for q,L in PA.items():
        for c,p in L:
            z=role(e,p)
            if z:                                         # also without a forename («des alt Statthalters Sohn»)
                for m in e['ms']:
                    if m['r']==c: KNOWN[m['id']][q]=z
def clash(x,y):
    """two roots contradict: a named father or mother differs, here or further up"""
    if x==y: return False
    kx,ky=KNOWN.get(x,{}),KNOWN.get(y,{})
    return any((agree if q=='vater' else magree)(kx[q],ky[q]) is False or clash(find(kx[q]['id']),find(ky[q]['id'])) for q in kx if q in ky)
def union(a,b,why):
    """joins two mentions unless what is known of their parents contradicts; parents that agree are joined along"""
    if not a or not b: return False
    x,y=find(a['id']),find(b['id'])
    if x==y: return True
    kx,ky=KNOWN[x],KNOWN[y]; both=[q for q in('vater','mutter') if q in kx and q in ky]
    if clash(x,y): return False
    U[y]=x; WHY.append((a['id'],b['id'],why)); pairs=[(kx[q],ky[q]) for q in both]; KNOWN[x]={**ky,**kx}
    for p,q in pairs: union(p,q,'Eltern derselben Person')
    return True
def nm(a,b): return bool(a and b) and fsim(a['v'],b['v']) and ssim(a['n'],b['n'])
def agree(a,b):
    """None unknown, True same, False different forename (of a father, usually)."""
    return None if not a or not b or not a['v'] or not b['v'] else fsim(a['v'],b['v'])
def magree(a,b):
    """mothers: the family name has to fit as well"""
    r=agree(a,b)
    return False if r and a['n'] and b['n'] and not ssim(a['n'],b['n']) else r
PL=lambda s:{base(x) for x in re.split(r'[,;/]| zu | im | in | bei | auf ',' '+(s or '')+' ') if len(base(x))>3 and base(x) not in('trub','kirchgemeinde','vorder','hinter')}
def place(a,b): return bool(PL(a['w'])&PL(b['w']))
def parish(e): return re.sub(r'(.)\1',r'\1',base(re.split(r'[,(]| K[at]n?t?\.? | C[at]?n?t?\.? | im | i\. | in | zu | St\.? |-',re.sub(r'^(zu|in|im) ','',e.get('ort') or ''))[0]).replace('th','t').replace('y','i').replace('ck','k')).replace(' ','')
def bday(e):
    k=role(e,'kind') or role(e,'verstorben'); return k and date(k['g'] or k.get('gb') or '') or (date(e['iso']) if e['t']=='t' else None)
checks=collections.defaultdict(list)
T=[e for e in E if e['t']=='t']; Dd=[e for e in E if e['t']=='d']; Eh=[e for e in E if e['t']=='e']
births=collections.defaultdict(list)
for e in T:
    k=role(e,'kind')
    if not k: continue
    e['b']={x for x in(date(k['g']),date(e['iso'])) if x}
    for x in e['b']: births[x].append(e)
def fam(e): return role(e,'vater'),role(e,'mutter')
IX={v:index19.check(v,[e for e in E if e['vol']==v],lambda e:[m for m in e['ms'] if m['r']=='kind'],lambda e:role(e,'vater')) for v in sorted(AUSW)}
WIN=[(D.date(1838,5,1),D.date(1840,7,31)),(D.date(1859,11,15),D.date(1862,9,1))]
inwin=lambda d:any(a<=d<=b for a,b in WIN)
# death -> baptism
for e in Dd:
    v=role(e,'verstorben'); q=v and date(v.get('gb') or '')
    if not q: continue
    f,mu=fam(e); best=None; prec=1 if (e['a'][2] or 0) else (16 if (e['a'][1] or 0) else 200)
    for delta in range(0,46 if prec<200 else 201):
        for x in {q+D.timedelta(delta),q-D.timedelta(delta)}:
            for t in births.get(x,()):
                k=role(t,'kind')
                if not nm(k,v): continue
                tf,tm=fam(t); ok=[agree(f,tf),magree(mu,tm)]
                if False in ok: continue
                if ok.count(True)>=1 and (delta<=3 or (ok.count(True)==2)): best=best or (delta,t)
        if best: break
    if e['vol']==30 and inwin(q): checks['tod'].append([e['id'],best[1]['id'] if best else '',best[0] if best else None,v['w']])
    if best:
        t=best[1]; e['taufe']=t['id']; why=f"Alter beim Tod ergibt den {q.day}.{q.month}.{q.year}; Taufe/Geburt laut Taufrodel {best[0]} Tage daneben, Eltern gleich" if best[0] else f"Alter beim Tod ergibt genau den Geburts- oder Tauftag laut Taufrodel, Eltern gleich"
        union(role(t,'kind'),v,why); tf,tm=fam(t)
        if agree(f,tf): union(tf,f,'Eltern desselben Kindes')
        if agree(mu,tm): union(tm,mu,'Eltern desselben Kindes')
# K Trub 19 names the parents' wedding day: a second scribe, a second reading
EP=collections.defaultdict(list)
for e in Eh:
    g,b=role(e,'braeutigam'),role(e,'braut')
    if e['vol'] in(26,27) and g and b and date(e['iso']): EP[sur(g['n']),sur(b['n'])].append((g,b,e))
for t in T:
    f,mu=fam(t)
    if t['vol'] not in AUSW or not f or not mu or not t['cop']>='1853-01-20': continue
    L=[(abs((date(t['cop'])-date(e['iso'])).days),e['id']) for g,b,e in EP.get((sur(f['n']),sur(mu['n'])),()) if fsim(f['v'],g['v']) and fsim(mu['v'],b['v'])]
    checks['trautag'].append([t['id'],*(min(L)[::-1] if L else ('',None))])
# marriage -> baptism
for e in Eh:
    for r in('braeutigam','braut'):
        p=role(e,r); g=p and date(p['g'])
        if not g: continue
        hit=list({t['id']:t for x in(g,date(p.get('gt') or '')) if x for t in births.get(x,()) if nm(role(t,'kind'),p)}.values())
        here=bool(re.search(r'\b(hier|allhier|trub)\b',base(p.get('gp',''))))
        if inwin(g) and here and e['vol'] in(26,27): checks['ehe'].append([e['id'],r,hit[0]['id'] if hit else ''])
        if len(hit)==1:
            t=hit[0]; union(role(t,'kind'),p,'Taufdatum im Eherodel stimmt mit dem Taufrodel überein, Name gleich')
            f=role(e,'vater_'+r); mu=role(e,'mutter_'+r); tf,tm=fam(t)
            if agree(f,tf): union(tf,f,'Eltern desselben Kindes')
            if agree(mu,tm): union(tm,mu,'Eltern desselben Kindes')
# parents of several children: both names, and a grandfather or the farm
PR=[]
for e in T+[x for x in Dd if role(x,'vater') and role(x,'mutter')]:
    f,mu=fam(e)
    if f and mu and f['v'] and mu['v'] and f['n'] and mu['n'] and e['y']: PR.append((e,f,mu,role(e,'grossvater_v'),role(e,'grossvater_m')))
ix=collections.defaultdict(list)
for x in PR: ix[sur(x[1]['n']),sur(x[2]['n'])].append(x)
fams=0; WEAK=[]
for L in ix.values():
    for i,(e,f,mu,gv,gm) in enumerate(L):
        for (e2,f2,mu2,gv2,gm2) in L[i+1:]:
            if abs(e['y']-e2['y'])>24 or fore(f['v'])!=fore(f2['v']) or fore(mu['v'])!=fore(mu2['v']): continue
            a=[agree(gv,gv2),agree(gm,gm2)]; pl=place(f,f2); ort=bool(parish(e)) and parish(e)==parish(e2); cop=bool(e['cop']) and e['cop']==e2['cop']
            if False in a: continue
            if e['cop'] and e2['cop'] and abs((date(e['cop'])-date(e2['cop'])).days)>400: continue      # two different weddings
            x,y=bday(e),bday(e2)
            if x and y and e['t']==e2['t']=='t' and 3<abs((x-y).days)<250: continue                      # no mother has two children so close
            # K Trub 18-20 only: where both grandfathers are named, the second agrees in 97 % once the first does, and the father's
            # father agrees in 97 % of the couples with the same names and place of baptism (scripts/measure19.py)
            if {e['vol'],e2['vol']}<=AUSW and not cop and (a.count(True)==1 and not(pl or ort) or not a.count(True) and ort): WEAK.append((e,e2,f,f2,mu,mu2,'Gleiches Elternpaar (Taufen der Auswärtigen): beide Namen, '+('ein Grossvater' if a.count(True) else 'gleicher Taufort')+', kein Widerspruch'))
            if a.count(True)==2 or (a.count(True)==1 and (pl or ort)) or (pl and e['t']!=e2['t']) or cop:
                why='Gleiches Elternpaar: beide Namen'+(', beide Grossväter' if a.count(True)==2 else ', ein Grossvater' if a.count(True) else '')+(', gleicher Hof' if pl else ', gleicher Taufort' if ort else '')+(', gleicher Trautag' if cop else '')
                if not union(f,f2,why): continue
                union(mu,mu2,why)
                k1,k2=role(e,'kind'),role(e2,'kind')
                if k1 and k2 and k1['g'] and k1['g']==k2['g'] and fore(k1['v'])==fore(k2['v']): union(k1,k2,'Dieselbe Taufe ist zweimal eingetragen: Name, Geburtstag und Eltern gleich')
                if a[0]: union(gv,gv2,why)
                if a[1]: union(gm,gm2,why)
                fams+=1
for e,e2,f,f2,mu,mu2,why in WEAK:
    if union(f,f2,why): union(mu,mu2,why); fams+=1
# groom+bride = parents of a later baptism
LATE=[]
for e in Eh:
    g,b=role(e,'braeutigam'),role(e,'braut')
    if not g or not b: continue
    for (t,f,mu,gv,gm) in ix.get((sur(g['n']),sur(b['n'])),()):
        if t['y']<e['y'] or t['y']-e['y']>25 or not fsim(f['v'],g['v']) or not fsim(mu['v'],b['v']): continue
        full=fore(f['v'])==fore(g['v']) and fore(mu['v'])==fore(b['v'])      # weddings give all forenames, baptisms often one
        a=[agree(role(e,'vater_braeutigam'),gv),agree(role(e,'vater_braut'),gm)]
        if False in a: continue
        if not full and t['vol'] not in AUSW: continue
        if a.count(True)<1 or not full:                                # no father named: the wedding entry has to know the town, or the baptism the wedding day
            o=re.split(r'[ ,(.]',re.sub(r'^(zu|in|im) ','',t['ort']))[0]; day=t['cop'] and t['cop']==e['iso']
            if t['vol'] not in AUSW or t['y']-e['y']>20 or not(day or len(o)>3 and re.search(rf'\b{re.escape(o)}\b',e['x'])): continue
            LATE.append((g,f,b,mu,'Trauung und spätere Taufe nennen dasselbe Paar '+('und denselben Trautag' if day else 'und denselben Ort')+', kein Widerspruch')); continue
        why='Trauung und spätere Taufe nennen dasselbe Paar'+(' mit denselben Vätern' if a.count(True)==2 else ' mit demselben Vater')
        if union(g,f,why): union(b,mu,why)
for g,f,b,mu,why in LATE:
    if union(g,f,why): union(b,mu,why)
# couples whose two family names are a rare combination: at most one such couple in the index 1835-1875. Where the fathers are named
# on both sides they agree in 98.6 % (scripts/measure_rare.py), most of the rest being spellings
C,cst=couples(); NP=collections.defaultdict(set)
for c in C:
    a,b=c['a'],c['b']; k=(c['vol'],c['s'],*sorted((fore(a[0]),fore(b[0]))))
    NP[sur(a[1]),sur(b[1])].add(k); NP[sur(b[1]),sur(a[1])].add(k)
CP=collections.defaultdict(list)
for e in E:
    for a,b in(('vater','mutter'),) if e['t'] in 'td' else (('braeutigam','braut'),('vater_braeutigam','mutter_braeutigam'),('vater_braut','mutter_braut')) if e['vol'] in(26,27) else ():
        x,y=role(e,a),role(e,b)
        if x and y and e['y']>=1835 and all((x['v'],x['n'],y['v'],y['n'])) and '?' not in x['v']+x['n']+y['v']+y['n']: CP[sur(x['n']),sur(y['n']),fore(x['v']),fore(y['v'])].append((e,x,y,a))
why='Gleiches Paar: alle vier Namen gleich, das Paar der Familiennamen steht im Eheregister 1835–1875 höchstens einmal, kein Widerspruch'
for (n1,n2,*_),L in CP.items():
    if len(NP[n1,n2])>1 or n1==n2: continue
    for i,(e,x,y,a) in enumerate(L):
        for (e2,x2,y2,a2) in L[i+1:]:
            if a==a2=='braeutigam' or abs(e['y']-e2['y'])>(25 if 'vater_' not in a+a2 else 40): continue
            if 'braeutigam' in(a,a2) and a!=a2:                    # the wedding comes before the children, and long before theirs
                w,o,q=(e,e2,a2) if a=='braeutigam' else (e2,e,a)
                if o['y']<w['y']-(0 if q=='vater' else -16): continue
            p,q=bday(e),bday(e2)
            if p and q and e['t']==e2['t']=='t' and 3<abs((p-q).days)<250: continue
            if clash(find(x['id']),find(x2['id'])) or clash(find(y['id']),find(y2['id'])): continue
            if union(x,x2,why): union(y,y2,why)
# ---------- index couples ----------
bypage=collections.defaultdict(list)
for e in Eh:
    if e['vol'] in(25,26,27):
        s=bookpage(e['k'])
        if e['vol']==25 and int(e['k'][11:15])==167: continue
        e['bs']=s; bypage[e['vol'],s].append(e)
yp=collections.defaultdict(dict)
for (v,s),L in bypage.items():
    ys=[x['y'] for x in L if x['y']]
    if ys: yp[v][s]=collections.Counter(ys).most_common(1)[0][0]
ENDS={25:{1:1835,330:1852},26:{1:1853,272:1864},27:{1:1865,325:1875}}
def approx(v,s):
    P=sorted({**ENDS[v],**yp[v]}.items())
    if s<=P[0][0]: return P[0][1]
    for (a,ya),(b,yb) in zip(P,P[1:]):
        if a<=s<=b: return round(ya+(yb-ya)*(s-a)/(b-a))
    return P[-1][1]
extra=[]; rc=collections.Counter(); ALIAS={}              # index couples whose entry is read: old addresses keep working
def ab(q,v):
    """forename of the index, often shortened there («Soph. Olymp.»), against the one of the entry"""
    if fsim(q,v): return True
    V=base(v).split()+fore(v).split(); Q=[x for x in re.split(r'[\s]+',q or '') if x]
    return bool(Q and V) and any(x.endswith('.') for x in Q) and all(any(w.startswith(base(x)) if x.endswith('.') else fsim(x,w) for w in V) for x in Q if base(x))
def sn(a,b): a,b=sur(a),sur(b); return bool(a and b) and (ssim(a,b) or min(len(a),len(b))>4 and lev(a,b)<=2)
def score(c,e):
    """(names that agree, of four; both family names agree; index order of the two)"""
    g,b=role(e,'braeutigam'),role(e,'braut'); o=(0,False,g,b)
    if not g or not b: return o
    for x,y in((g,b),(b,g)):
        S=[sn(m['n'],q[1]) or bool(m['m'] and sn(m['m'],q[1])) for m,q in((x,c['a']),(y,c['b']))]; o=max(o,(sum(S)+ab(c['a'][0],x['v'])+ab(c['b'][0],y['v']),all(S),x,y),key=lambda z:z[:2])
    return o
byvol=collections.defaultdict(list)
for (v,_),L in bypage.items(): byvol[v]+=L
for n,c in enumerate(C):
    c['id']=f"r{c['vol']}-{c['s']}-{n}"; hit=None
    for e in bypage.get((c['vol'],c['s']),()):
        sc,both,x,y=score(c,e)
        if (sc>=3 or both) and (not hit or sc>hit[0]): hit=(sc,e,x,y)
    if not hit:                                              # page number misread: all four names and one digit off, a single candidate
        L=[(e,z) for e in byvol[c['vol']] if lev(str(e['bs']),str(c['s']))<=1 for z in [score(c,e)] if z[0]==4]
        if len(L)==1: e,(sc,_,x,y)=L[0]; hit=(sc,e,x,y); rc['andere_seite']+=1
    if (c['vol'],c['s']) in bypage: rc['reg']+=1; rc['treffer']+=bool(hit); rc['vier']+=bool(hit) and hit[0]==4
    if hit: ALIAS[c['id']]=[hit[1]['id'],hit[2]['id'],hit[3]['id']]; hit[1].setdefault('reg',[]).append(c['L']); c['e']=hit[1]['id']; c['m']=(hit[2]['id'],hit[3]['id']); continue
    if (c['vol'],c['s']) in bypage: checks['regfehl'].append([c['id'],c['vol'],c['s'],*c['a'],*c['b'],len(c['L'])])
    y=approx(c['vol'],c['s'])
    # an unread marriage entry, known from the index
    ms=[]
    for j,q in enumerate((c['a'],c['b'])):
        z=c['z'] if j==0 else ''; m={'e':c['id'],'r':'ehe_reg','v':clean(q[0]),'n':clean(q[1]),'m':'','o':'','w':'','st':clean(z),'vw':'','g':'','y':y,'t':'r','i':j,'id':f"{c['id']}-{j}"}; M.append(m); U[m['id']]=m['id']; ms.append(m)
    extra.append({'id':c['id'],'t':'r','vol':c['vol'],'bs':c['s'],'y':y,'ms':ms,'L':c['L'],'u':c['u']})
ehes=sum(len(L) for L in bypage.values()); rc['ehen']=ehes; rc['ehen_im_reg']=sum('reg' in e for L in bypage.values() for e in L)
# ---------- persons ----------
G=collections.defaultdict(list)
for m in M: G[find(m['id'])].append(m)
allE={**BY,**{x['id']:x for x in extra}}
pid={}; P={}
for root,ms in G.items():
    ms.sort(key=lambda m:(m['y'] or 9999,m['id'])); i=ms[0]['id']
    for m in ms: pid[m['id']]=i
    names=collections.Counter((m['v'],m['n']) for m in ms if m['v'] and m['n']) or collections.Counter((m['v'],m['n']) for m in ms)
    v,n=max(names,key=lambda x:(names[x],len(x[0])))
    P[i]={'id':i,'v':v,'n':n,'ms':ms}
json.dump({'pid':pid},(ROOT/'readings/.pid.json').open('w'))
def rel(e):
    R={m['r']:pid[m['id']] for m in e['ms'] if m['r'] not in('pate','patin','andere','kind')}; o=[]
    def add(a,b,x,y):
        if a and b and a!=b: o.append((a,b,x)); o.append((b,a,y))
    kids=[pid[m['id']] for m in e['ms'] if m['r']=='kind']+([R['verstorben']] if 'verstorben' in R else [])
    if e['t'] in 'tdf':
        for k in kids: add(k,R.get('vater'),'vater','kind'); add(k,R.get('mutter'),'mutter','kind')
        add(R.get('vater'),R.get('mutter'),'partner','partner'); add(R.get('vater'),R.get('grossvater_v'),'vater','kind'); add(R.get('mutter'),R.get('grossvater_m'),'vater','kind')
        add(R.get('verstorben'),R.get('ehepartner'),'partner','partner')
    if e['t']=='e':
        add(R.get('braeutigam'),R.get('braut'),'partner','partner')
        for r in('braeutigam','braut'): add(R.get(r),R.get('vater_'+r),'vater','kind'); add(R.get(r),R.get('mutter_'+r),'mutter','kind')
        for r in('braeutigam','braut'): add(R.get('vater_'+r),R.get('mutter_'+r),'partner','partner')
    if e['t']=='r': a,b=[pid[m['id']] for m in e['ms']]; add(a,b,'partner','partner')
    for m in e['ms']:
        if m['r'] in('pate','patin'):
            for k in kids: add(k,pid[m['id']],m['r'],'patenkind')
    return o
REL=collections.defaultdict(dict)
for e in allE.values():
    for a,b,x in rel(e): REL[a].setdefault((x,b),[]).append(e['id'])
def born(p):
    for key,q in(('g','geb'),('gb','alter')):
        for m in p['ms']:
            if m.get(key): return m[key],('get' if m['r'] in('braeutigam','braut') else q)
    for m in p['ms']:
        if m['r']=='kind' and m['t']=='t' and BY[m['e']]['iso']: return BY[m['e']]['iso'],'get'
    return '',''
FEM=set('anna barbara elisabeth katharina magdalena margaritha verena rosina maria marianna christina susanna luise louise lina ida emma sophie bertha karolina caroline julie marie rosa lucia salome eva sara cleophe esther judith friederike adelheid emilie amalia jenny cecile henriette josephine wilhelmine agatha regina dorothea ursula apollonia henrica bendichta'.split())
index=[];persons={}
for i,p in P.items():
    ms=p['ms']; R=[m['r'] for m in ms]; b,bq=born(p); ys=[m['y'] for m in ms if m['y']]
    sex='w' if any(r in('mutter','patin','braut','mutter_braut','mutter_braeutigam') for r in R) else 'm' if any(r in('vater','pate','braeutigam','pfarrer') or r.startswith(('grossvater','vater_')) for r in R) else ('w' if fore(p['v']).split() and fore(p['v']).split()[0] in FEM else 'm' if p['v'] else '')
    dth=next((BY[m['e']]['iso'] for m in ms if m['r']=='verstorben' and BY[m['e']]['iso']),'') or next((m['gst'] for m in ms if m.get('gst')),'')
    org=collections.Counter(m['o'] for m in ms if m['o']); wo=[]
    for m in ms:
        if m['w'] and m['w'] not in wo: wo.append(m['w'])
    for m in ms:
        q=BY[m['e']]['ort'] if m['e'] in BY and m['r'] in('kind','vater','mutter') else ''
        if q and q not in wo: wo.append(q)
    fa=next((x[1] for x in REL[i] if x[0]=='vater'),''); mar=next((m['m'] for m in ms if m['m']),'')
    ty=''.join(sorted({'r' if m['t']=='r' else {'kind':'t','braeutigam':'e','braut':'e','verstorben':'d','pate':'p','patin':'p','pfarrer':'x'}.get(m['r'],'v') for m in ms}))
    index.append([i,p['v'],p['n'],mar,sex,b,bq,dth,min(ys) if ys else 0,max(ys) if ys else 0,org.most_common(1)[0][0] if org else '',wo[:2],ty,P[fa]['v'] if fa in P else '',len({m['e'] for m in ms}),sur(p['n']),fore(p['v'])])
    persons[i]={'ev':[[m['e'],m['r'],' '.join(x for x in(m['v'],m['n']) if x)+(f" (verh. {m['m']})" if m['m'] else ''),m['o'],m['w'],m['st'],m['vw']] for m in ms],'rel':[[x,b,sorted(set(v))] for (x,b),v in REL[i].items()]}
why=collections.defaultdict(list)
for a,b,w in WHY: why[pid[a]].append(w)
for i,w in why.items(): persons[i]['why']=[[x,n] for x,n in collections.Counter(w).most_common()]
# possible marriages: parents in a baptism ~ one couple of the index with the same four names
ci=collections.defaultdict(list)
for x in extra:
    a,b=x['ms']
    for f,m in((a,b),(b,a)): ci[sur(f['n']),fore(f['v']),sur(m['n']),fore(m['v'])].append(x)
pl=0
for (e,f,mu,gv,gm) in PR:
    L=[x for x in ci.get((sur(f['n']),fore(f['v']),sur(mu['n']),fore(mu['v'])),()) if -1<=e['y']-x['y']<=27 and (not e['cop'] or abs(int(e['cop'][:4])-x['y'])<=2)]
    L={x['id']:x for x in L}.values()
    for x in L:
        for m,o in((f,0),(mu,1)):
            q=next(z for z in x['ms'] if nm(z,m)) if any(nm(z,m) for z in x['ms']) else None
            if q:
                for a,b in((pid[m['id']],pid[q['id']]),(pid[q['id']],pid[m['id']])):
                    c=persons[a].setdefault('ml',[]); r=[b,'wahrscheinlich' if len(L)==1 else 'möglich','Elternpaar der Taufe und Paar im Eheregister haben dieselben vier Namen'+('' if len(L)==1 else f'; {len(L)} solche Paare')]
                    if r not in c: c.append(r); pl+=1
# parents' wedding named in the baptism (from 1838 on), 1835 or later: the couple has to stand in the index
for (e,f,mu,gv,gm) in PR:
    m=re.search(r'co?pu?l?i?[a-z]*\.?[^0-9]{0,40}.{0,14}?\b(18[34]\d)\b',e['x'].replace('\n',' ')[:170],re.I) if e['t']=='t' and e['vol'] not in AUSW else None
    m=int(m[1]) if m else int(e['cop'][:4]) if e['vol']==18 and e['cop'] else 0
    if 1836<=m<=min(e['y'],1852 if e['vol']==18 else 9999):
        L=[c for c in C if abs(approx(c['vol'],c['s'])-m)<=1 and any(ssim(a[1],f['n']) and ssim(b[1],mu['n']) and fsim(a[0],f['v']) and fsim(b[0],mu['v']) for a,b in((c['a'],c['b']),(c['b'],c['a'])))]
        checks['copl'].append([e['id'],m,L[0]['id'] if L else '',len(L)])
# ---------- places ----------
PC=collections.defaultdict(lambda:[collections.Counter(),set()])
def pkey(s):
    s=re.sub(r"^(auf'?m|auf der|auf dem|auf|in der|im|in|zu|bei|an der|am|ob|unter|zum|zur|v|von)\s+",'',s.strip(),flags=re.I); return s
for m in M:
    for w in (m['w'],m['o'],BY[m['e']]['ort'] if m['r'] in('kind','vater','mutter') and m['e'] in BY else ''):
        for x in re.split(r'[,;]| bei | im | in (?=[A-ZÄÖÜ])',w or ''):
            x=pkey(x); x=re.sub(r'^(K|Kg|Kh|KG|Kt|Ct|Gh|Bez|Amt)\.? .*','',x).strip(' .')
            k=re.sub(r'(.)\1',r'\1',base(x).replace('th','t').replace('y','i').replace('ck','k')).replace(' ','')
            if len(k)>3 and re.match('[A-ZÄÖÜ]',x): PC[k][0][x]+=1; PC[k][1].add(pid[m['id']])
places=[{'k':k,'n':c.most_common(1)[0][0],'f':[a for a,_ in c.most_common(6)],'p':sorted(s)} for k,(c,s) in PC.items()]
places.sort(key=lambda x:-len(x['p']))
# ---------- output ----------
O=ROOT/'site/data'
def out(n,o): (O/n).write_text(json.dumps(o,ensure_ascii=False,separators=(',',':'))); print(n,(O/n).stat().st_size//1024,'KB')
pages={}
ent={}
def pg(k):
    key=k[:14]+k[14:15]; b=H[k[:15]]; pages[k]=[b['w'],b['h'],*b[k[-1]]]; return k
for e in E:
    ent[e['id']]=[e['t'],e['vol'],pg(e['k']),e['s'],e['nr'],e['iso'],e['y'],e['yq'],e['d'],e['x'],e['a'],e['box'],e['u'],[[pid[m['id']],m['r']] for m in e['ms']],e.get('taufe',''),[[pg(k),i] for L in e.get('reg',[]) for k,i in L],[e['ort'],e['cop'],e['bem'],int(e['str']),e.get('ix'),e['verk'],int(e['nv']),int(e['geb'])]]
for x in extra: ent[x['id']]=['r',x['vol'],pg(x['L'][0][0]),str(x['bs']),'','',x['y'],'reg','','',None,None,[],[[pid[m['id']],m['r']] for m in x['ms']],'',[[pg(k),i] for k,i in x['L']],['','','',0]]
index.sort(key=lambda r:(not base(r[2]),base(r[2]),base(r[1]),r[8]))
out('alias.json',{k:[e,pid[a],pid[b]] for k,(e,a,b) in ALIAS.items()}); out('persons.json',index); out('person.json',persons); out('entries.json',ent); out('pages.json',pages); out('places.json',places)
rl=load('register.jsonl'); need={(k,i) for x in ent.values() for k,i in x[15]}
out('register.json',{f'{k}|{i}':[rl[k][i].get(z,'') for z in('n','v','pv','pn','s','z')] for k,i in need})
multi=sum(len({m['e'] for m in p['ms']})>1 for p in P.values())
stat={'eintraege':collections.Counter(e['t'] for e in E),'personen':len(P),'nur_register':sum(r[12]=='r' for r in index),'mehrfach':multi,'paare_register':len(C),'halbseiten':len(raw)-len(SKIP),'registerseiten':len(rl),'baende':{v:[*VOL[v],sum(e['vol']==v for e in E)] for v in VOL},'jahre':collections.Counter(str(e['y']//10*10) for e in E if e['y']),'gruende':collections.Counter(w.split(':')[0].split(';')[0][:60] for *_,w in WHY)}
q={'register':{str(v):{a:cst[v,a] for a in('doppelt','vier','gleich','einfach','gleichname')} for v in(25,26,27)},'register_eintrag':rc,'tod':checks['tod'],'ehe':checks['ehe'],'copl':checks['copl'],'trautag':checks['trautag'],'regfehl':checks['regfehl'],'register_taufen':{str(v):{k:x for k,x in I.items() if k[0]!='_'} for v,I in IX.items() if I}}
json.dump({v:{k:x for k,x in I.items() if k[0]=='_'} for v,I in IX.items()},(ROOT/'readings/.index19.json').open('w'),ensure_ascii=False)
json.dump({'stat':stat,'q':q},(ROOT/'readings/.check.json').open('w'),ensure_ascii=False)
print(json.dumps(stat,ensure_ascii=False)); print({k:(v if len(v)<12 else len(v)) for k,v in q.items()}); print('mögliche Trauungen',pl)
