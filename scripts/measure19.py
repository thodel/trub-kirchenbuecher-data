"""How often would a weaker rule join two different couples? Measured on pairs of baptisms in K Trub 18-20 where everything is named."""
import sys
src=open('scripts/build_data.py').read().split("# groom+bride")[0]
sys.path.insert(0,'scripts'); sys.argv=['scripts/x.py']; g={'__file__':'scripts/build_data.py','__name__':'b'}
exec(compile(src,'b','exec'),g); globals().update({k:v for k,v in g.items() if not k.startswith('__')})
import collections
c=collections.Counter()
for L in ix.values():
    for i,(e,f,mu,gv,gm) in enumerate(L):
        for (e2,f2,mu2,gv2,gm2) in L[i+1:]:
            if e['vol'] not in AUSW or e2['vol'] not in AUSW or fore(f['v'])!=fore(f2['v']) or fore(mu['v'])!=fore(mu2['v']): continue
            o='gleicher Ort' if parish(e) and parish(e)==parish(e2) else 'anderer Ort'
            a=[agree(gv,gv2),agree(gm,gm2)]
            x,y=bday(e),bday(e2); close=bool(x and y and 3<abs((x-y).days)<250)
            if None not in a:
                c[o,'beide bekannt',a.count(True)]+=1
                if a[0]: c[o,'Vatersvater gleich → anderer',a[1]]+=1
                if a[1]: c[o,'Muttersvater gleich → anderer',a[0]]+=1
            if a[0] is not None: c[o,'nur Vatersvater betrachtet',a[0]]+=1
            c[o,'zu enge Geburten',close, 'Wid' if False in a else 'ok%d'%a.count(True)]+=1
for k,v in sorted(c.items(),key=str): print(k,v)
