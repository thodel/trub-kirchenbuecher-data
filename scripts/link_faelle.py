"""Single cases found by comparing baptisms with the address books, each checked by hand against entry and image.

usage: link_faelle.py <checkout of vernetzte-schweiz>  (after link_vs.py)  ->  adds to links/vernetzte_schweiz.json
The general rule of link_vs.py needs both names of a couple and Trub as origin; these persons are tied by occupation,
household, or an origin other than Trub. A person is named by entry and role, because person ids change when entries are joined.
"""
import csv,gzip,json,sys
from common import ROOT
VS=sys.argv[1]
def rid(c,*a): return [f'{c}:{x}' for x in a]
FAELLE=[
 ('18-0183l-2','vater','sicher',1839,True,rid('aarau','1869-gebaeude-044-E031'),
  ['Name und Beruf («Ladenhändler», «Ladenhandlung»)','Heimatort im Adressbuch «Trub»','Ehe- und Taufrodel nennen Aarau als Wohn- und Taufort']),
 ('18-0183l-2','kind','sicher',1848,False,rid('aarau','1877-gebaeude-042-E027','1879-gebaeude-010-E042','1881-gebaeude-010-E038','1888-einwohner-132-L013','1888-gebaeude-075-L045','1892-einwohner-141-L020','1896-gebaeude-040-L013','1896-einwohner-158-L009'),
  ['Name; in den gelesenen Bänden der einzige Hermann Siegenthaler im passenden Alter','Heimatort im Adressbuch «Trub»','in Aarau getauft','1877 im selben Haus (772) wie die Mutter, Siegenthaler geb. Waßmer']),
 ('27-0161r-2','braeutigam','sicher',1875,True,rid('aarau','1877-gebaeude-021-E018','1879-gebaeude-045-E002','1884-einwohner-029-L034','1888-einwohner-109-L023','1892-einwohner-116-L028','1896-einwohner-125-L032','1899-einwohner-122-L024','1901-einwohner-113-L047','1913-einwohner-169-L031'),
  ['Familiennamen beider Eheleute (Hauri–Siegenthaler)','Vorname','Heimatort im Adressbuch «Seengen», wie im Eherodel','Eherodel nennt Aarau als Wohnort']),
 ('18-0043l-2','kind','sicher',1844,False,rid('basel','1868-einwohner-109-E018'),
  ['Voller Name','Heimatort im Adressbuch «Trueb, Bern»','in Basel getauft und getraut','1868 an derselben Adresse wie die Mutter Verena (Rheingasse 47)']),
 ('27-0122r-6','braeutigam','wahrscheinlich',1873,True,rid('basel','1874-einwohner-089-E050','1877-einwohner-119-E042','1880-einwohner-138-E039'),
  ['Familiennamen beider Eheleute (Krähenbühl–Ebner)','Vorname','Beruf Buchdrucker wie 1868','Ehe- und Taufrodel nennen Basel','Heimatort im Adressbuch nicht genannt']),
 ('27-0122r-6','braeutigam','möglich',1873,True,rid('basel','1883-einwohner-149-E022','1884-einwohner-157-E063','1885-einwohner-152-E023','1886-einwohner-161-E001','1887-einwohner-167-E010','1888-einwohner-165-E022','1889-einwohner-168-E009'),
  ['Familiennamen beider Eheleute (Krähenbühl–Ebner)','Vorname nur «Aug.»','Beruf Buchdrucker','dagegen: Die Witwe heisst ab 1890 Stephanie, die Frau im Eherodel Amalia']),
 ('18-0043l-2','mutter','sicher',1844,False,rid('basel','1868-einwohner-109-E019','1870-einwohner-104-E041','1874-einwohner-089-E017'),
  ['Name','Heimatort im Adressbuch «Trueb, Bern»','Taufrodel nennt Basel als Taufort des Sohnes','1868 an derselben Adresse wie der Sohn Ernst August (Rheingasse 47)']),
 ('18-0043l-2','mutter','wahrscheinlich',1844,False,rid('basel','1880-einwohner-138-E041'),
  ['Name und Beruf (Zettlerin)','gleiche Adresse wie 1874 (Mittlere Strasse 123)','Heimatort im Adressbuch nicht genannt']),
]
if __name__=='__main__':
    E=json.load((ROOT/'site/data/entries.json').open()); F=ROOT/'links/vernetzte_schweiz.json'; L=[x for x in json.load(F.open()) if not x.get('fall')]
    want={r for f in FAELLE for r in f[5]}; row={}; ent={}
    for c in {r.split(':')[0] for r in want}:
        with gzip.open(f'{VS}/data/norm/ab_entries/{c}.csv.gz','rt') as f:
            for r in csv.DictReader(f):
                if r['id'] in want: row[r['id']]=r
    with gzip.open(f'{VS}/links/entities.csv.gz','rt') as f:
        for l in csv.reader(f):
            if l[0] in want: ent[l[0]]=l[1]
    assert set(row)==set(ent)==want,want-set(row)-set(ent)
    G={}
    for ev,role,g,ym,h,ids,why in FAELLE:
        p,=[i for i,r in E[ev][13] if r==role]
        for r in ids:
            x=G.setdefault((p,ent[r]),{'p':p,'e':ent[r],'g':g,'why':why,'m':row[r]['municipality'],'q':'ab','ev':ev,'ym':ym,'h':h,'r':[],'fall':1})
            assert x['g']==g; x['r'].append([int(row[r]['volume'][:4]),r,row[r]['text']])
    have={(x['p'],x['e']) for x in L}; N=[x for k,x in G.items() if k not in have]
    for x in N: x['r'].sort()
    rank=('sicher','wahrscheinlich','möglich'); L=sorted(L+N,key=lambda x:(rank.index(x['g']),x['m'],x['p']))
    F.write_text(json.dumps(L,ensure_ascii=False,indent=1)); print(len(N),'neu,',len(L),'zusammen')
