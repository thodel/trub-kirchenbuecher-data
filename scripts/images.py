"""Local working copies of the half pages for the viewer (site/img, not in git). usage: images.py <dir with halves>"""
import json,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image
from common import ROOT
O=ROOT/'site/img'
def one(k):
    o=O/f'{k}.jpg'
    if o.exists(): return 0
    im=Image.open(Path(sys.argv[1])/f'{k}.jpg').convert('RGB'); im.thumbnail((1700,2300)); im.save(o,quality=74,progressive=True); return 1
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: print(sum(ex.map(one,json.load((ROOT/'site/data/pages.json').open()))),'neu')
