"""Selected pages of col 23824: image (long side <=4032) + latest PAGE XML text. Reads only."""
import io,json,re,sys,urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageOps
from agentic_historian.ruemlang import transkribus_pages as tp
Image.MAX_IMAGE_PIXELS=None
out=Path(sys.argv[1]); sel=json.loads(sys.argv[2])
for d in('pages','xml'):(out/d).mkdir(exist_ok=True,parents=True)
ids={}
for l in (out/'manifest.jsonl').open():
    r=json.loads(l); ids[r['vol']]=r['docId']
ts=tp.TkSession().authenticate(); jobs=[]
def doc(v):
    c=ts.get_json(f"{tp.API}/collections/23824/{ids[int(v)]}/fulldoc","doc")
    return [(f"K_Trub_{int(v):02d}_p{int(p['pageNr']):04d}",p) for p in c['pageList']['pages'] if int(p['pageNr']) in set(sel[v])]
with ThreadPoolExecutor(4) as ex:
    for j in ex.map(doc,sel): jobs+=j
def one(j):
    k,p=j; f=out/'pages'/f'{k}.jpg'; x=out/'xml'/f'{k}.xml'; s=None
    if not f.exists():
        im=ImageOps.exif_transpose(Image.open(io.BytesIO(urllib.request.urlopen(p['url'],timeout=60).read()))).convert('L'); s=im.size
        im.thumbnail((4032,4032),Image.LANCZOS); im.save(f,'JPEG',quality=85)
    if not x.exists():
        v=p['tsList']['transcripts'][0]; r=ts.get(v['url'])
        if r.status_code==200: x.write_bytes(re.sub(rb'<(Creator|TranskribusMetadata)[^>]*>([^<]*</Creator>)?',b'',r.content))
    return k,s
with ThreadPoolExecutor(12) as ex: r=list(ex.map(one,jobs))
print(len(r),'pages',r[:3],r[-2:])
