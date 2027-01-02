import json,sys,unittest
from pathlib import Path
R=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(R/'scripts'))
from names import fsim,ssim
from spouse import spouses
D=lambda n:json.loads((R/'site/data'/f'{n}.json').read_text())
class Data(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.P={r[0]:r for r in D('persons')}; c.X=D('person'); c.E=D('entries'); c.G=D('pages')
    def test_references(self):
        for k,e in self.E.items():
            self.assertIn(e[2],self.G)
            for p,_ in e[13]: self.assertIn(p,self.P,k)
            if e[14]: self.assertIn(e[14],self.E)
        for i,x in self.X.items():
            for _,b,ev in x['rel']: self.assertIn(b,self.P); self.assertTrue(all(v in self.E for v in ev))
    def test_court_entries_are_tied_to_places_only(self):
        J=D('gericht'); K={x['k'] for x in D('places')}
        self.assertTrue(set(J['places'])<=K); self.assertEqual({i for l in J['places'].values() for i in l}-set(range(len(J['rows']))),set())
        for x in J['rows']: self.assertIn(x[4],('sicher','wahrscheinlich')); self.assertTrue(x[7].endswith(f'#/e/{x[1]}/1'))
        for l in J['places'].values(): self.assertEqual(len(l),len({J['rows'][i][1] for i in l}))
    def test_genealogy(self):
        G=json.loads((R/'site/data/genealogy.json').read_text()); up=G['up']; born={p[0]:p[5] for p in json.loads((R/'site/data/persons.json').read_text())}; ids=set(born)
        self.assertTrue(G['roots'])
        for r in G['roots']: self.assertIn(r[0],ids); self.assertNotIn(r[0],up); self.assertGreaterEqual(r[4],3)
        tops={r[0] for r in G['roots']}
        for i,u in up.items():
            self.assertIn(i,ids); self.assertIn(u[1],('belegt','wahrscheinlich','möglich')); self.assertEqual(u[1]=='belegt',u[2] in 'vu')
            if u[2] in 'vu':                                                          # ages between parent and child are possible
                b,c=born.get(u[0],''),born.get(i,'')
                if b and c: self.assertTrue(15<=int(c[:4])-int(b[:4])<=75,(u[0],i))
            j,n=i,0
            while j in up: j=up[j][0]; n+=1; self.assertLess(n,40,i)      # no circle, every line ends at a progenitor
            self.assertIn(j,tops)
    def test_relations_are_mutual(self):
        back={'vater':'kind','mutter':'kind','partner':'partner','pate':'patenkind','patin':'patenkind'}
        for i,x in self.X.items():
            for r,b,_ in x['rel']:
                if r in back: self.assertTrue(any(q[0]==back[r] and q[1]==i for q in self.X[b]['rel']),(i,r,b))
    def test_no_cycles_or_absurd_lives(self):
        for i,x in self.X.items():
            par={b for r,b,_ in x['rel'] if r in('vater','mutter')}; kid={b for r,b,_ in x['rel'] if r=='kind'}
            self.assertFalse(par&kid,i); self.assertNotIn(i,par|kid)
            self.assertLessEqual(sum(r=='vater' for r,*_ in x['rel']),1,i); self.assertLessEqual(sum(r=='mutter' for r,*_ in x['rel']),1,i)
            p=self.P[i]
            if p[5] and p[7]: self.assertLessEqual(p[5][:4],p[7][:4],i)
            ys=[self.E[v[0]][6] for v in x['ev'] if v[1] in('kind','vater','mutter','braeutigam','braut','verstorben') and self.E[v[0]][6]]      # fathers of spouses are named long after their death
            if ys: self.assertLess(max(ys)-min(ys),60,i)
            if p[8] and p[9]: self.assertLess(p[9]-p[8],90,i)
    def test_merges_carry_a_reason(self):
        for i,x in self.X.items():
            if len({v[0] for v in x['ev']})>1: self.assertTrue(x.get('why'),i)
    def test_no_transkribus_accounts(self):
        for f in [*(R/'site/data').glob('*.json'),*(R/'readings').glob('*')]:
            if f.is_file(): self.assertNotIn('@',f.read_text(),f.name)
    def test_old_index_addresses_lead_on(self):
        A=D('alias'); self.assertGreater(len(A),4000)
        for k,(e,a,b) in A.items(): self.assertNotIn(k,self.E); self.assertIn(e,self.E); self.assertIn(a,self.P); self.assertIn(b,self.P)
    def test_marriages_agree_with_the_other_books(self):
        q=json.loads((R/'site/data/quality.json').read_text())['q']; t=[x for x in q['trautag'] if x[1]]
        self.assertGreater(sum(x[2]==0 for x in t)/len(t),.9); self.assertGreater(q['register_eintrag']['ehen_im_reg']/q['register_eintrag']['ehen'],.98)
    def test_links_to_the_address_books(self):
        L=json.loads((R/'links/vernetzte_schweiz.json').read_text()); V=D('vs')
        for x in L: self.assertIn(x['p'],self.P); self.assertTrue(x['why'] and x['r'])
        self.assertEqual(len(L),len({(x['p'],x['e'] or x['r'][0][1]) for x in L})); self.assertEqual(sum(map(len,V.values())),len(L))
        h,=[p for p,r in self.E['18-0183l-2'][13] if r=='kind']; f,=[p for p,r in self.E['18-0183l-2'][13] if r=='vater']
        self.assertIn('aarau:1877-gebaeude-042-E027',{r[1] for x in L if x['p']==h for r in x['r']})
        self.assertIn('18-0019l-1',{v[0] for v in self.X[f]['ev']})      # Hermann's father is the one of the other Aarau baptisms
    def test_names(self):
        self.assertTrue(fsim('Christen','Christian') and ssim('Wüthrich','Wütrich') and ssim('Wasmer','Waßmer'))
        self.assertFalse(fsim('Hans','Peter') or ssim('Beer','Burri'))
        self.assertEqual(spouses('get. hier, 22. Sept. 1837; adm.')[0][1],'1837-09-22')
if __name__=='__main__': unittest.main()
