"""Cut the spreads at the gutter -> half/<key>_{l,r}.jpg + halves.json (offsets, for boxes back on the spread)."""
import json,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
P=Path('ingest/pages'); H=Path('half'); H.mkdir(exist_ok=True)
def one(f):
    im=Image.open(f); W,Hh=im.size; s=800/W; a=np.asarray(im.resize((800,int(Hh*s))))<110
    h=a.shape[0]; col=a.mean(0); row=a.mean(1)
    # paper = columns/rows less than 60% dark
    xs=np.where(col<.6)[0]; ys=np.where(row<.75)[0]; x0,x1,y0,y1=xs[0],xs[-1],ys[0],ys[-1]
    # drop grey (dithered) background: longest run
    b=a[y0:y1,:]; c=b.mean(0); sm=np.convolve(c,np.ones(3)/3,'same')
    lo,hi=int(x0+(x1-x0)*.38),int(x0+(x1-x0)*.62)
    g=lo+int(np.argmax(sm[lo:hi])); 
    if sm[g]<.35: g=(x0+x1)//2
    k=f.stem; o={'w':W,'h':Hh,'g':round(g/800,4)}
    ov=.012
    for n,(l,r) in {'l':(max(0,x0/800-.01),g/800+ov),'r':(g/800-ov,min(1,x1/800+.01))}.items():
        t,bm=max(0,y0/h-.01),min(1,y1/h+.01); box=(int(l*W),int(t*Hh),int(r*W),int(bm*Hh)); c=im.crop(box)
        c.thumbnail((2600,2600)); c.save(H/f'{k}_{n}.jpg',quality=85); o[n]=box
    return k,o
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex: d=dict(ex.map(one,sorted(P.glob('*.jpg'))))
    json.dump(d,open('halves.json','w'))
    ks=[k for i,k in enumerate(d) if not (k.startswith('K_Trub_11') and i%5)]; sh=Image.new('RGB',(8*240,((len(ks)+7)//8)*190),'white')
    for i,k in enumerate(ks):
        im=Image.open(P/f'{k}.jpg').convert('RGB'); dr=ImageDraw.Draw(im); o=d[k]
        for n,c in(('l','red'),('r','blue')): dr.rectangle(o[n],outline=c,width=22)
        im.thumbnail((236,186)); ImageDraw.Draw(im).text((3,3),k[7:],fill='green'); sh.paste(im,(i%8*240,i//8*190))
    sh.save('cuts.jpg'); print(len(d),sh.size)
