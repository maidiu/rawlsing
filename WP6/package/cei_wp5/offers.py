"""Read-only structural envelopes. Local source addresses are never actor keys."""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd
from astra_wp4 import digest
from dunya_wp4.ledger import require

DOMAINS = ('U-C','U-M','U-T','U-R','U-X')
ISO = ('LBN','PSE','JOR','USA','FRA','TUR','RUS')


def shared(left, right):
    require(left in DOMAINS and left == right, 'no implicit join')
    return left


def value(pair):
    require(type(pair) is list and len(pair)==2 and all(type(i) is int for i in pair)
            and pair[1]>0 and gcd(*pair)==1, 'noncanonical quantity')
    return Fraction(*pair)


def intersection(a,b,left,right):
    shared(left,right)
    x,y = value(a),value(b)
    require(0<x<=1 and 0<=y<=1, 'marginal')
    lo,hi = max(Fraction(),x+y-1),min(x,y)
    return (lo,hi),(lo*Fraction(x.denominator,x.numerator),hi*Fraction(x.denominator,x.numerator))


def inspect_fact(n,r,note):
    area,unit,v,lo,hi,basis = r[2],*r[6:11]
    for q in (lo,v,hi):
        if q is not None:
            value(q)
    if n==36:
        require(area in ISO, 'income aggregate')
    if n in (33,34,35):
        require(unit=='SCALE_UNRESOLVED' and note['amount']=='WITHHELD'
                and v is lo is hi is None, 'scale')
    if n==24:
        require(note['additive'] is False and note['detail_for']==[23,r[11][0]], 'case detail')
    if n==32:
        require(basis!='MISSING', 'missing has no value')
        if basis=='UPPER_OPEN':
            require(v is None and lo==[0,1] and hi==[1,2], 'open boundary')


class Envelope:
    def __init__(self,catalog,data,holds):
        require(catalog['authority']==data['authority']=='REPLAY_ONLY' and
                data['default']=='NO_INFERENCE' and data['join']=='NONE' and
                data['universe']=='UNASSIGNED', 'inference')
        self.holds = holds['holds']
        self.residual = data['open_conditions']
        self.index = {}
        self.facts = data['facts']
        used = {k:set() for k in self.facts}
        sources,areas = Counter(),set()
        censored = 0
        for area,start,end,refs in data['windows']:
            key = area,start,end
            require(key not in self.index, 'window')
            self.index[key] = refs
            for role,ids in refs.items():
                for i in ids:
                    n,row,extra = self.facts[role][i]
                    require(i>=0 and i not in used[role] and tuple(row[2:5])==key and
                            catalog['sources'][n-1]['role']==role, 'unwarranted reference')
                    used[role].add(i)
                    inspect_fact(n,row,extra)
                    if n>=29:
                        require(area in ISO, 'out of frame')
                        areas.add(area)
                    sources[n]+=1
                    censored+=int(n==32 and row[10]=='UPPER_OPEN')
        require(all(len(used[k])==len(v) for k,v in self.facts.items()), 'orphan')
        self.counts = {k:len(v) for k,v in used.items()}
        panels = holds['panels']
        self.report = dict(native_areas=len({k[0] for k in self.index}),iso3=sorted(areas),
            windows=len(self.index),roles=self.counts,conditions=self.residual,rows=sum(sources.values()),
            missing_held=panels['32']['reported_values']['MISSING'],
            left_censored_source=panels['32']['reported_values']['LEFT_CENSORED'],
            left_censored_projected=censored,details_only=sources[24],cases=sources[23],
            amount_withheld=sum(sources[i] for i in (33,34,35)),
            income_held=panels['36']['rule']['income_rows_blocked'],world=digest(data))

    def request(self,role,i):
        require(role not in self.holds, 'BLOCKED_EXPLICIT_AUTHORITY')
        require(role in self.facts and 0<=i<len(self.facts[role]), 'not a structural handle')
        return self.facts[role][i],self.residual[role]


def rosters(account,lower,upper,claims):
    """Enumerate possible simultaneous indivisible claims against ONE shared corridor."""
    lo,hi = value(lower),value(upper)
    require(account and 0<=lo<=hi, 'account')
    require(len(set(w for w,q in claims))==len(claims) and all(value(q)>0 for w,q in claims),
            'duplicate or invalid demand')
    out = []
    for bits in product((0,1),repeat=len(claims)):
        need=sum((value(q)*b for (_,q),b in zip(claims,bits)),Fraction())
        if need<=hi:
            out.append(dict(account=account,roster=[w for (w,_),b in zip(claims,bits) if b],
                            required=need,guaranteed=need<=lo,open=(max(lo,need),hi)))
    return dict(condition='NO_PRIVATE_ALLOCATION',branches=out)


class Channel:
    """Registered offer handles can enter only a specific delivery or a public settlement."""
    def __init__(self,envelope,role,i):
        self.offer = envelope.request(role,i)
        self.posts = []

    def state(self):
        return digest((self.offer,self.posts))

    def publish(self,room,who):
        from dunya_wp4.world import route
        return room.act(who,route('notice',(digest(self.offer),)))

    def settle(self,surface):
        if surface.made and surface.words:
            self.posts.append((surface.actor,surface.words,surface.changes))
