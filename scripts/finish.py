"""links/ and the checks -> site/data/vs.json, site/data/quality.json"""
import json,collections
from common import ROOT
O=ROOT/'site/data'; D=lambda n,o:(O/n).write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')))
vs=collections.defaultdict(list)
for x in json.load((ROOT/'links/vernetzte_schweiz.json').open()): vs[x['p']].append([x['e'],x['g'],x['m'],x['why'],[[y,t] for y,_,t in x['r']][:12],x['q']])
c=json.load((ROOT/'readings/.check.json').open()); c['vergleich']=json.load((ROOT/'readings/.compare.json').open())
c['vs']=collections.Counter(x[1] for v in vs.values() for x in v)
D('vs.json',vs); D('quality.json',c); print(c['vs'],len(vs))
