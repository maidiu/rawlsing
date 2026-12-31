"""One immutable boundary edition, normalized by source and effective period."""
import hashlib
from fractions import Fraction
from .contracts import ROLES, COLUMNS, ROOT, open_edition, require, request, wire, digest

RESIDUALS={
 'D1':['SITE_LINK_UNRESOLVED','NO_SUCCESSOR_JOIN'],
 'D2':['PAYER_OPEN','PERFORMER_OPEN','RECIPIENT_OPEN','DISPLACEMENT_OPEN'],
 'D3':['SUBSTITUTE_OPEN','ENFORCEMENT_OPEN','EXIT_COST_OPEN'],
 'D4':['EXERCISE_OPEN','IMPLEMENTATION_OPEN'],
 'D5':['TRANSFER_OPEN','COUNTERPART_OPEN'],
 'D6':['CONTROL_OPEN','REVERSE_DEPENDENCE_OPEN'],
 'D7':['DELIVERY_OPEN','LOCAL_REACH_OPEN'],
 'D8':['PAIRING_OPEN','NO_PRIVATE_ALLOCATION']}


def pair(x):
    return [x.numerator,x.denominator]


def detail(n,r):
    """Only algebra on the matched native denominator. No joining of rows."""
    v=r[7]
    name=r[5]
    notes={}
    if n==31 and name=='SL_DOM_TSPD':
        q=Fraction(*v)
        require(0<=q<=100,'daily share')
        # No household conversion. Complement includes all other activity.
        notes['mean_daily_minutes']=pair(q*Fraction(1440,100))
        notes['other_minutes']=pair((100-q)*Fraction(1440,100))
        notes['free_minutes']='UNIDENTIFIED'
    if n==31 and name=='SI_COV_MATNL':
        q=Fraction(*v)
        require(0<=q<=100,'coverage')
        notes['uncovered_pct_same_frame']=pair(100-q)
    if n==4:
        q=Fraction(*v)
        notes['complement_same_frame']=pair(1-q)
        notes['placement']='UNIDENTIFIED'
    if n in (33,34,35):
        notes={'at_origin':'ACCESS_OPEN','at_destination':'ACCESS_OPEN',
               'return_right':'UNOBSERVED','co_presence':'UNOBSERVED','amount':'WITHHELD'}
    if n==23:
        notes={'trade':r[11][3],'arms':r[11][4],'military':r[11][5],'finance':r[11][6],
               'travel':r[11][7],'other':r[11][8]}
    if n==24:
        notes={'detail_for':[23,r[11][0]],'additive':False}
    return notes


def compile_edition(raw):
    tables=open_edition(raw)
    catalog={'contract':0,'version':'C0_1','edition':ROOT,'sources':[],'columns':COLUMNS,
             'clock':'CUSTODY_DATE_ONLY','interval':'CLOSED_REPORTING_YEARS',
             'annual_precision':'NO_DAY_OR_HOUR_INFERENCE','authority':'REPLAY_ONLY'}
    strata={role:[] for role in ROLES}
    journal=hashlib.sha256()
    reports={}
    predictions=[]
    cases={}
    for src,rows in tables:
        n=src['source']
        catalog['sources'].append(src)
        role=src['role']
        for r in rows:
            member,i,site,a,b,q,unit,v,lo,hi,basis,tags=r
            request(src,src['universe'],src['known_on'],a,r)
            if n==23 and tags[6]=='1':
                cases[tags[0]]=[tags[1:3],a,b]
            if n==24:
                require(cases.pop(tags[0],None)==[tags[1:3],a,b],'case identity')
            bucket=(site,a,b)
            if bucket not in reports:
                reports[bucket]={}
            edition=reports[bucket]
            if role not in edition:
                edition[role]=[]
            j=len(strata[role])
            # One copy per source observation. Window entries reference that copy.
            strata[role].append([n,r,detail(n,r)])
            edition[role].append(j)
            journal.update(wire([role,j,n,r])+b'\n')
    require(not cases and all(strata.values()),'closure')
    windows=[]
    for (site,a,b),index in sorted(reports.items()):
        # A common address indexes parallel evidence, not a population intersection.
        windows.append([site,a,b,index])
        for role,handles in sorted(index.items()):
            channel_set=sorted({tables[strata[role][i][0]-1][0]['channel'] for i in handles})
            predictions.append([site,a,b,role,channel_set,len(handles)])
    envelope={'contract':1,'version':'C1_1','catalog':digest(wire(catalog)),
              'offer':'BOUNDARY_INTEGRAL','consumer':'STRUCTURAL_REPLAY','universe':'UNASSIGNED',
              'windows':windows,'window_columns':['area','from_year','through_year','references'],
              'references':'ZERO_BASED_PER_ROLE','fact_columns':['source','record','detail'],
              'facts':strata,'open_conditions':RESIDUALS,
              'default':'NO_INFERENCE','join':'NONE','authority':'REPLAY_ONLY'}
    return {'contract0':catalog,'contract1':envelope,
            'proof':{'edition':ROOT,'world':digest(wire(envelope)),'chronicle':journal.hexdigest(),
                     'prediction':digest(wire(predictions)),'coverage_queries':len(predictions),
                     'windows':len(windows),'role_counts':{k:len(v) for k,v in strata.items()}}}
