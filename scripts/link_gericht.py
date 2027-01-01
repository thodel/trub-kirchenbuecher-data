"""Court entries naming a place of these church books -> site/data/gericht.json.

    python3 scripts/link_gericht.py VERNETZTE_VORMODERNE

Reads links/orte_pfarrei.csv there (vv/pfarreien.py). Places only: nothing here says that a person of the church books
stood before the court, and the site shows it on the pages of places alone. «möglich» is left out."""
import csv, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; VV=Path(sys.argv[1]).expanduser(); sys.path.insert(0,str(VV))
from vv.pfarreien import base, key
PAR=ROOT.name.split('-')[0] if len(sys.argv)<3 else sys.argv[2]
conf=json.loads((VV/'config/pfarreien/pfarreien.json').read_text())[PAR]
with (VV/'links/orte_pfarrei.csv').open() as f: R=[r for r in csv.DictReader(f) if r['pfarrei']==PAR and r['stufe']!='möglich']
L=json.loads((ROOT/'site/data/places.json').read_text())
main=key(conf['name']); rows,places=[],{}
at={}
for x in L:
    for n in {x['n'],*x['f']}:
        at.setdefault(key(n),set()).add(x['k']); at.setdefault('~'+base(n.split(',')[0].removeprefix('im ').removeprefix('in der ').removeprefix('auf der ').removeprefix('auf dem ')),set()).add(x['k'])
for r in R:
    farm=r['ort_id'].startswith('hof:'); name=r['ort'].split(' (')[0]
    ks=at.get('~'+base(name) if farm else key(name),set())
    if farm and f"({conf['name']})" in r['ort']: ks=ks|at[main]
    if not ks: continue
    i=len(rows); rows.append([r['quelle'],r['eintrag'],int(r['jahr'] or 0),r['titel'],r['stufe'],r['beleg'] or r['regel'],r['ort'] if farm else '',r['url']])
    for k in sorted(ks): places.setdefault(k,[]).append(i)
# one entry, several farms: one line on the page of the parish
for k,l in places.items():
    best={}
    for i in l:
        o=best.get(rows[i][1])
        if o is None or (rows[o][6] and not rows[i][6]): best[rows[i][1]]=i
    places[k]=list(best.values())
(ROOT/'site/data/gericht.json').write_text(json.dumps({'rows':rows,'places':places},ensure_ascii=False,separators=(',',':')))
print(PAR,len(rows),'Zeilen;',{k:len(v) for k,v in sorted(places.items(),key=lambda x:-len(x[1]))[:16]})
