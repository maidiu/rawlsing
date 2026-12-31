"""Contract 0 and Contract 1. All input is by value, with a closed edition root."""
import hashlib
import json
import math
import re

ROOT='d539b8053cac457673ef23fc3638178fc1e0f42136e2d813b968c64ea3f52aef'
COLUMNS=['member','row','area','from_year','through_year','quantity','unit','value',
         'lower','upper','basis','facets']
SOURCES=('source','producer','support_hash','members','role','kind','grain','channel','scope',
         'universe','issuer','authorization','exclusions','population','identity','consumer',
         'known_on','expiry','supersedes','resolution','support_rows','records','evaluation_partition_role',
         'evidence_use','route','proof')
CHANNELS=('ACCESS','REACH','REGISTRATION','SANCTION','SCHEDULE','FLOW','ROUTE','CHANNEL')
DOMAINS=('U-C','U-M','U-T','U-R','U-X')
ROLES=('D1','D2','D3','D4','D5','D6','D7','D8')
UNITS=('CASE','CIT_SHARE','CODE','COUNT','FRACTION_RECORDED','INDEX','INDEX_2015_100',
       'KG_PER_CON_USD','KM2','LEGAL_INDEX','LISTED_COUNT','MONTHS_IMPORTS','NATIVE_CODE',
       'PCT_ENERGY','PCT_EXPORTS_INCOME','PCT_GDP','PCT_GNI','PCT_MERCH_IMPORTS','PERCENT',
       'PERCENTAGE_AS_RECORDED','PT_EXGR_T','RATE_SOURCE','SCALE_UNRESOLVED','SCORE',
       'SHARE_SOURCE','SIPRI_TIV','TONNES','USD','USD_BILLION','USD_CURRENT','USD_MILLION')
SYMBOL=re.compile('[A-Z0-9_-]{1,80}')
DIGEST=re.compile('[0-9a-f]{64}')


def require(ok,detail):
    if not ok:
        raise ValueError(detail)


def wire(x):
    return json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':'),sort_keys=True).encode()


def digest(b):
    return hashlib.sha256(b).hexdigest()


def closed_symbol(s):
    require(type(s) is str and SYMBOL.fullmatch(s),'outside alphabet')


def rational(z):
    require(type(z) is list and len(z)==2 and all(type(i) is int for i in z)
            and z[1]>0 and math.gcd(*z)==1,'invalid rational')


def validate_source(src,n,rows):
    require(type(src) is dict and set(src)==set(SOURCES),'source shape')
    require(type(src['source']) is int and src['source']==n and src['role'] in ROLES,'source order')
    for k in ('producer','kind','grain','scope'):
        closed_symbol(src[k])
    require(src['issuer']=='FF_RESEARCH_1' and src['authorization']=='DESCRIBE_ONLY'
            and src['route']=='RESEARCH_ONLY' and src['evaluation_partition_role'] in ('P1','P2','P4')
            and src['evidence_use']=='EXTERNAL_CONTEXT' and src['identity']=='SOURCE_LOCAL'
            and src['universe']=='UNASSIGNED' and src['consumer']=='STRUCTURAL_REPLAY'
            and src['channel'] in CHANNELS and src['expiry']=='END_OF_REPLAY'
            and src['known_on']==20261225 and src['supersedes'] is None,'authority')
    require(src['exclusions']==['NO_ALLOCATION','NO_SETTLEMENT','NO_PERSON_LINK','NO_IMPLICIT_JOIN']
            and src['resolution']=='AS_REPORTED' and src['population']=='NATIVE_FRAME','scope')
    require(type(src['members']) is list and src['members'] and
            all(type(x) is str and DIGEST.fullmatch(x) for x in
                [src['support_hash'],src['proof']]+src['members']),'missing provenance')
    require(type(rows) is list and type(src['records']) is int and len(rows)==src['records']
            and type(src['support_rows']) is int and src['support_rows']>0,'support')
    require(digest(wire(rows))==src['proof'],'changed record')
    require(bool(rows)==(src['scope']!='WITHHELD'),'empty release')


def validate_row(src,row):
    require(type(row) is list and len(row)==len(COLUMNS),'record shape')
    j,i,area,a,b,name,unit,v,lo,hi,basis,tags=row
    require(type(i) is int and i>0 and type(j) is int and 0<=j<len(src['members']),'locator')
    require(type(a) is int and type(b) is int and 1700<=a<=b<=2026,'interval')
    require(type(tags) is list and len(tags)<=10,'facet count')
    for t in [area,name,*tags]:
        closed_symbol(t)
    require(unit in UNITS and basis in ('REPORTED','SOURCE_BOUNDS','UPPER_OPEN','CELL_ONLY','CATEGORICAL'),
            'quantity sort')
    for bound in (v,lo,hi):
        if bound is not None:
            rational(bound)
    require((basis=='SOURCE_BOUNDS')==((lo is not None or hi is not None) and basis!='UPPER_OPEN'),
            'bound status')
    require((v is None)==(basis in ('UPPER_OPEN','CELL_ONLY','CATEGORICAL')),'value status')
    if v is not None:
        require((not lo or lo[0]*v[1]<=v[0]*lo[1]) and (not hi or v[0]*hi[1]<=hi[0]*v[1]),'source interval')
    n=src['source']
    require((basis=='CELL_ONLY')==(unit=='SCALE_UNRESOLVED')==(n in (33,34,35)),'unit conflict')
    require((basis=='CATEGORICAL')==(unit=='CODE'),'categorical')
    if basis=='UPPER_OPEN':
        require(n==32 and lo==[0,1] and hi==[1,2] and unit=='PERCENT','censoring')
    if n>=29:
        require(area in ('LBN','PSE','JOR','USA','FRA','TUR','RUS'),'geographic scope')
    if n in (23,24):
        require(unit=='CASE' and len(tags)==(9 if n==23 else 4),'case slots')
    if n==4:
        require(v and 0<=v[0]<=v[1] and unit=='FRACTION_RECORDED','marginal')


def open_edition(raw):
    # There is no caller-supplied issuer, replacement digest or escape hatch.
    require(type(raw) is bytes and digest(raw)==ROOT,'unapproved edition')
    packet=json.loads(raw)
    require(wire(packet)==raw and set(packet)=={'version','columns','tables'} and
            packet['version']=='INTEGRAL_1' and packet['columns']==COLUMNS,'canonical edition')
    require(type(packet['tables']) is list and len(packet['tables'])==36,'source roster')
    for n,(src,rows) in enumerate(packet['tables'],1):
        validate_source(src,n,rows)
        for row in rows:
            validate_row(src,row)
    return packet['tables']


def common_domain(a,b):
    require(a in DOMAINS and a==b,'no shared universe')
    return a


def request(src,scope,known,year,row):
    require(scope==src['universe']=='UNASSIGNED' and src['consumer']=='STRUCTURAL_REPLAY','no reassignment')
    require(type(known) is int and known==src['known_on'] and type(year) is int and
            row[3]<=year<=row[4],'outside observation')
    return [src['source'],row[0],row[1],row[5]]
