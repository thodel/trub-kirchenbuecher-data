"""Baptism place/date of the spouses, from the wording of the marriage entry («gt. Wynigen 20 März 1835»)."""
import re
MON=[('jan|jen|jän',1),('feb|horn',2),('mär|mer|marz',3),('apr',4),('mai|may|maj',5),('jun|brach',6),('jul|heum',7),('aug',8),('sep|herbst|7ber|7br',9),('okt|oct|wein|8ber|8br',10),('nov|winter|9ber|9br',11),('dez|dec|christm|xber|10ber|10br',12)]
def mon(s):
    s=s.lower()
    return next((n for p,n in MON if re.match(p,s)),0)
R=re.compile(r"\b(?:get|gt|getft|getauft|gtft|geb(?=[.:,]?\s*\d))\b[.:,]?\s*(.{0,60}?)\s*(\d{1,2})\s*[.:]?\s*(?:ten|t)?\s*([A-Za-zäöü0-9]{3,12})\.?\s*(1[78]\d\d|[0-4]\d(?=\.? *(?:adm|$)))",re.I)
def spouses(text):
    t=re.sub(r'\[[^\]]*\]','',text).replace('\n',' ')
    o=[]
    for m in R.finditer(t):
        q=mon(m[3])
        if not q: continue
        pl=re.sub(r'\b(uneh\w*|getauft|get|gt|adm\.?)\b','',m[1]).strip(' ,.:')
        if re.search(r'\b(v|von)\b',pl) and len(pl)>35: continue
        o.append((pl,f'{m[4] if len(m[4])==4 else 1800+int(m[4])}-{q:02d}-{int(m[2]):02d}'))
    return o
