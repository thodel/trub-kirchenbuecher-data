"""Normalised name keys for Trub church books (matching only; what is shown is always the reading)."""
import re,unicodedata
FN={'christian':'christe christenn christen christian christan cristan cristen christ chistian kristian griste christianus','johann':'hannss johannis johann johannes johanes hans hanss hanns jean joh johanes johan','niklaus':'niklaus nicklaus niklausen nicklausen niclausen niclauss nikolaus niclaus nicolaus klaus claus nicolas nikl niklauss','ulrich':'uelrich uhlrych uellrich ulrich uhlrich ulli ueli uli urich ullrich','elisabeth':'elssbeth elsbett elisabeth elsbeth elisabetha elsi elise elisa elisabet elsbet lisabeth elisabethe','katharina':'catharyna catarina katharina catharina kathrina cathrina trini cathri catrin katharine catharine katrina catrina kathri kathrin catherine','magdalena':'madleni magdalena madlena madle madlen magdalene madeleine magdalen','barbara':'barbar barbara barbel barbli barbra barb','margaritha':'margarithe margaritha margreth margret margaretha margrith margarita margarete margrit margreta margrita marguerite','verena':'verena vreni frena vrena verona','benedikt':'bendicht benedikt benedict bendict','joseph':'joseph josef jost_','jakob':'jakob jacob jaques jacques','friedrich':'friedrich fridrich frederic friederich frederich fritz','samuel':'samuel sam','peter':'peter petter pierre petrus','rosina':'rosina rosine rosa_','david':'david','daniel':'danniel daniel','marianna':'mariann mariane marianna mariana marianne','kaspar':'casper kaspar caspar gaspar','karl':'karl carl charles','ludwig':'ludwig louis ludi','abraham':'abraham abram','anna':'anna anni ana anne','maria':'maria marie marey','christina':'christina stini kristina christine cristina stina','susanna':'susanna susanne','melchior':'melchior melcher','michael':'michell michael michel','isaak':'isaak isaac','wilhelm':'wilhelm guillaume','rudolf':'rudolf rudolph','andreas':'andreas andres','bernhard':'bernhardt bernhard bernard','matthias':'matthys mathyss mathys matthias mathias mathis'}
F={v:k for k,s in FN.items() for v in s.split()}
def base(s):
    s=''.join(c for c in unicodedata.normalize('NFD',(s or '').lower().replace('ÿ','y').replace('ß','ss').replace('ä','ae').replace('ö','oe').replace('ü','ue')) if not unicodedata.combining(c))
    return re.sub(r'[^a-z ]','',s.replace('-',' ')).strip()
def fore(s):
    p=[F.get(w,w) for w in base(s).split()]
    if p[:2]==['maria','anna']: p=['marianna']+p[2:]
    return ' '.join(p)
def sur(s):
    s=base(s).split(' ')[-1] if base(s) else ''
    for a,b in(('th','t'),('dt','t'),('ck','k'),('tz','z'),('y','i'),('ie','i'),('ph','f'),('v','f'),('ae','e'),('ai','ei'),('c','k'),('kh','ch'),('flueh','flue'),('fluee','flue')): s=s.replace(a,b)
    return re.sub(r'(.)\1+',r'\1',s)
def fsim(a,b):
    a,b=set(fore(a).split()),set(fore(b).split()); return bool(a) and bool(b) and (a<=b or b<=a)
def lev(s,t):
    p=list(range(len(t)+1))
    for i,x in enumerate(s,1):
        q=[i]
        for j,y in enumerate(t,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
def ssim(a,b):
    a,b=sur(a),sur(b); return bool(a) and bool(b) and (a==b or (min(len(a),len(b))>4 and lev(a,b)<=1))
