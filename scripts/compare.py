"""Do two independent readings agree? Disagreement between readers, never quality: nobody has corrected these pages."""
import json,re,difflib,collections
from common import ROOT,load
from names import sur,base,lev
PER=[(1500,1699,'vor 1700'),(1700,1799,'1700–1799'),(1800,1834,'1800–1834'),(1835,1880,'1835–1875')]
Y={'01':1590,'02':1620,'03':1650,'04':1680,'05':1720,'21':1688,'22':1750}
def names(r): return [(p.get('vorname') or '',p.get('nachname') or '',p.get('rolle')) for p in r.get('personen') or [] if p.get('nachname')]
ent=lambda r:[x for x in r if x.get('typ') in('taufe','ehe','tod','familie')]
def main():
    A,B=load('eintraege_opus.jsonl'),load('eintraege_sonnet.jsonl'); R=collections.defaultdict(collections.Counter)
    years=lambda k:next((int(x['iso'][:4]) for x in A[k] if re.match(r'1[5-8]\d\d',x.get('iso') or '')),None) or next((int(x['jahr']) for x in A[k] if x.get('jahr')),None) or Y.get(k[7:9],1750)
    per=lambda k:next(n for a,b,n in PER if a<=years(k)<=b)
    for k in B:
        c=R[per(k)]; a,b=ent(A[k]),ent(B[k]); c['seiten']+=1; c['eintraege']+=len(a); c['eintraege_b']+=len(b)
        for x,y in zip(a,b):
            s,t=[re.sub(r'\s+',' ',z.get('text','')) for z in(x,y)]; m=difflib.SequenceMatcher(None,s,t,autojunk=False)
            c['zeichen']+=len(s); c['gleich']+=sum(q.size for q in m.get_matching_blocks())
            U={(r,sur(n)) for _,n,r in names(y)}
            for v,n,r in names(x): c['namen']+=1; c['namen_gleich']+=(r,sur(n)) in U
    for f in sorted((ROOT/'readings/kraken').glob('*.txt')):
        k=f.stem
        if k not in A: continue
        c=R[per(k)]; W={sur(w) for w in re.findall(r'\w{4,}',f.read_text())}
        for e in ent(A[k]):
            for v,n,r in names(e):
                q=sur(n); c['k_namen']+=1; c['k_treffer']+=any(q==w or (len(q)>4 and lev(q,w)<=1) for w in W)
        c['k_seiten']+=1
    out=[{'zeit':n,**R[n]} for *_,n in PER if n in R]
    json.dump(out,(ROOT/'readings/.compare.json').open('w'),ensure_ascii=False)
    for o in out: print(o['zeit'],o['seiten'],o['eintraege'],o['eintraege_b'],'Textabw. %.1f%%'%(100-100*o['gleich']/max(1,o['zeichen'])),'Fam.namen gleich %.0f%% v. %d'%(100*o['namen_gleich']/max(1,o['namen']),o['namen']),'kraken %.0f%% v. %d'%(100*o['k_treffer']/max(1,o['k_namen']),o['k_namen']))
main()
