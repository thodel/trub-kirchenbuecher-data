"""Normalised name keys for Trub church books (matching only; what is shown is always the reading)."""
import re,unicodedata
FN={'christian':'christe christenn christen christian christan cristan cristen christ chistian kristian griste christianus','johann':'hannss johannis johann johannes johanes hans hanss hanns jean joh johanes johan','niklaus':'niklaus nicklaus niklausen nicklausen niclausen niclauss nikolaus niclaus nicolaus klaus claus nicolas nikl niklauss','ulrich':'uelli uelrich uhlrych uellrich ulrich uhlrich ulli ueli uli urich ullrich','elisabeth':'elssbett elssbeth elsbett elisabeth elsbeth elisabetha elsi elise elisa elisabet elsbet lisabeth elisabethe','katharina':'catharyna catarina katharina catharina kathrina cathrina trini cathri catrin katharine catharine katrina catrina kathri kathrin catherine','magdalena':'madleni magdalena madlena madle madlen magdalene madeleine magdalen','barbara':'barbar barbara barbel barbli barbra barb','margaritha':'margarithe margaritha margreth margret margaretha margrith margarita margarete margarethe margritha margrit margreta margrita marguerite','verena':'verena vreni frena vrena verona','benedikt':'bendicht benedikt benedict bendict benedicht','joseph':'joseph josef jost_','jakob':'jakob jacob jaques jacques','friedrich':'friz friedrich fridrich frederic friederich frederich fritz','samuel':'samuel sam sammuel','peter':'peter petter pierre petrus','rosina':'rosina rosine rosa_','david':'david','daniel':'danniel daniel','marianna':'mariann mariane marianna mariana marianne','kaspar':'casper kaspar caspar gaspar','karl':'karl carl charles','ludwig':'ludwig louis ludi','abraham':'abraham abram','anna':'anna anni ana anne','maria':'maria marie marey','christina':'christina stini kristina christine cristina stina','susanna':'susanna susanne','melchior':'melchior melcher','michael':'michell michael michel','isaak':'isaak isaac isak','wilhelm':'wilhelm guillaume','rudolf':'rudolf rudolph','andreas':'andreas andres','bernhard':'bernhardt bernhard bernard','matthias':'matthys mathyss mathys matthias mathias mathis'}
# later and French forms (K Trub 18-20); «Auguste» stays apart, it is a man in French and a woman in German
FN.update({'amalia':'amalia amalie amelie','emilia':'emilia emilie','emil':'emil emile','karolina':'karolina karoline carolina caroline','luise':'luise louise luisa louisa','sophia':'sophia sophie','julia':'julia julie juelie juelia','julius':'julius jules jueles','julian':'julian julien juelien','eduard':'eduard edouard edward','august':'august','heinrich':'heinrich henri','gottlieb':'gottlieb gotlieb','gottfried':'gottfried gotfried','konrad':'konrad conrad','viktor':'viktor victor','viktorina':'viktorina victorine victorina viktorine','adolf':'adolf adolph adolphe','franz':'franz francois','franziska':'franziska francoise','georg':'georg george georges','eugen':'eugen eugene','eugenia':'eugenia eugenie','paulina':'paulina pauline','albertina':'albertina albertine','klara':'klara clara claire','friederika':'friederika friederike friedrike','philippina':'philippina philippine','moritz':'moritz moriz','hermann':'hermann herrmann','alphons':'alphons alfons alphonse','gustav':'gustav gustave','theresia':'theresia therese theresa','caecilia':'caecilia caecilie cecile','josephina':'josephina josephine josefine','luzia':'luzia lucia lucie','agatha':'agatha agathe','helena':'helena helene','mathilda':'mathilda mathilde','wilhelmina':'wilhelmina wilhelmine','bartholomaeus':'bartholomaeus barthlome bartlome barthelemy','markus':'markus marcus marc','ulysses':'ulysses ulysse','philipp':'philipp philippe','christoph':'christoph christophe','stephan':'stephan etienne','oskar':'oskar oscar','alois':'alois aloys','eleonora':'eleonora eleonore','regina':'regina regine','caesar':'caesar cesar','johanna':'johanna jeanne','susette':'susette suesette','lukas':'lukas lucas','ursus':'ursus urs','theodor':'theodor theodore','robert':'robert','augusta':'augusta','augustina':'augustina augustine','rosette':'rosette rosetta','leo':'leo leon','isabella':'isabella isabelle','walter':'walter walther','jeannette':'jeannette jeanette','adelheid':'adelheid adelaide'})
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
