"""Normalized journal replay versus an incremental overlapping conjunction index."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from collections import Counter, defaultdict
from dataclasses import dataclass
from astra_wp4 import digest, plain
from dunya_wp4.ledger import require
from dunya_wp5.settle import World, Event


@dataclass(frozen=True)
class Relation:
    name: str
    clauses: tuple                  # (fact, minimum, optional maximum)
    burden: tuple = ()

    def derive(self,facts,versions):
        unknown=tuple(k for k,lo,hi in self.clauses if k not in facts)
        failed=tuple(k for k,lo,hi in self.clauses if k in facts and
                     (facts[k]<lo or hi is not None and facts[k]>hi))
        support=tuple((k,versions.get(k)) for k,lo,hi in self.clauses)
        return dict(missing=unknown,failed=failed,open=not (failed or unknown),
                    legs=self.burden,support=support)


def projection(edges,charges,surfaces,head):
    result=dict(routes={k:v['legs'] for k,v in edges.items() if v['open']},
                edges=edges,burden=sorted((a,u,n) for (a,u),n in charges.items()),
                surfaces=surfaces)
    return plain(dict(result,restart=digest((head,result))))


def replay(events,relations,scope):
    facts,versions={},{}
    charges=Counter()
    surfaces=[]
    head=digest(scope)
    at=0
    for e in events:
        require(tuple(e.scope)==scope and e.prior==head and e.at>at,'broken prefix')
        at=e.at
        head=digest(e)
        facts.update(e.writes)
        versions.update((k,at) for k,_ in e.writes)
        for a,u,n in e.legs:
            charges[a,u]+=n
        surfaces.append(e.surface)
    # The table implementation checks each predicate against its latest row, independently
    # of the incremental edge builder. Unknown support differs from a witnessed failure.
    edges={}
    for r in relations:
        missing=[]
        failed=[]
        support=[]
        for k,lo,hi in r.clauses:
            support.append((k,versions.get(k)))
            if k not in versions:
                missing.append(k)
            elif not (lo<=facts[k] and (hi is None or facts[k]<=hi)):
                failed.append(k)
        edges[r.name]=dict(missing=missing,failed=failed,open=not missing and not failed,
                           support=support,legs=r.burden)
    return projection(edges,charges,surfaces,head)


class Index:
    def __init__(self,relations,scope):
        self.scope=scope
        self.head=digest(scope)
        self.by_key=defaultdict(set)
        self.rules={r.name:r for r in relations}
        require(len(self.rules)==len(relations),'relation key')
        self.facts={}
        self.version={}
        self.edges={}
        self.invalidations=[]
        self.charges=Counter()
        self.faces=[]
        for r in relations:
            for key,_,_ in r.clauses:
                self.by_key[key].add(r.name)
            self.refresh(r.name)

    def refresh(self,name):
        self.edges[name]=self.rules[name].derive(self.facts,self.version)

    def update(self,event):
        require(event.prior==self.head and tuple(event.scope)==self.scope,'journal branch')
        affected=set()
        for k,v in event.writes:
            affected.update(self.by_key[k])
            self.facts[k]=v
            self.version[k]=event.at
        for name in sorted(affected):
            self.invalidations.append((name,event.at,self.edges.pop(name)['support']))
            self.refresh(name)
        for a,u,n in event.legs:
            self.charges[a,u]+=n
        self.faces.append(event.surface)
        self.head=digest(event)

    def read(self,head):
        require(self.head==head,'stale journal')
        for k,e in self.edges.items():
            require(all(self.version.get(key)==at for key,at in e['support']),'stale relation')
        return projection(self.edges,self.charges,self.faces,self.head)

    @classmethod
    def restore(cls,wire,relations,scope,expected):
        obj=cls(relations,scope)
        for d in json.loads(wire):
            obj.update(Event(**d))
        require(obj.head==expected,'restart truncation')
        return obj


class Field(World):
    def __init__(self,branch,relations,**kw):
        super().__init__(branch,**kw)
        self.rules=relations
        self.warm=Index(relations,self.scope)
        self.subscribers.append(self.warm)
        self.comparisons=[]

    def compare(self):
        # Close and reopen the persisted prefix. Neither restart gets the warm tables.
        with TemporaryDirectory() as directory:
            file=Path(directory).joinpath('settled.json')
            file.write_bytes(self.export())
            persisted=file.read_bytes()
        b=replay(tuple(Event(**e) for e in json.loads(persisted)),self.rules,self.scope)
        d=self.warm.read(self.head)
        cold=Index.restore(persisted,self.rules,self.scope,self.head).read(self.head)
        require(b==d==cold,'continuation drift')
        self.comparisons.append([x['restart'] for x in (b,d,cold)])
        return b

    def has(self,key):
        return self.values.get(key,0)>0


def service_rules():
    inputs=(('rota',1,None),('key',1,None),('reserve',1,None),('staff',2,None),
            ('busy',0,0),('decision',1,None))
    return (Relation('entry',inputs[:2]),Relation('physical',inputs,(('a','CARE_MIN',30),)),
            Relation('credited',inputs+(('issue',1,None),('rule',1,None),('veto',0,0)),
                     (('fund','LOCAL_CURRENCY_MINOR',1),)),
            Relation('renew',(('fund',1,None),('key',1,None),('veto',0,0))))


def establish(w,delegation=True,genesis=False,origin=True,contribute=True):
    if not genesis:
        w.issue('founder','office','open',dict(rota=1,key=1,issue=1,rule=1,staff=2,decision=1,
                reserve=2,veto=0,busy=0,fund=2,founder=1,board=1,council=0))
        w.compare()
        m=w.issue('board','office','replace',dict(founder=0,key=0,issue=0))
        w.issue('founder','site','pass',dict(key=1),seen=(m.at,))
        w.issue('new','archive','copy',dict(rota=1))
        grant=w.issue('board','office','delegate',dict(issue=1),allowed=delegation)
        if grant.made:
            w.issue('new','office','receive',seen=(grant.at,))
    else:
        w.issue('a','site','bring',dict(tool=1,share_a=1))
        w.issue('b','site','bring',dict(share_b=1),allowed=contribute)
        w.compare()
        a=w.issue('a','site','offer',dict(record=1),allowed=origin and w.has('tool'))
        b=w.issue('b','site','agree',dict(rule=1,rota=1,staff=2,busy=0,veto=0),
                  allowed=a.made and w.has('share_b'),seen=(a.at,) if a.made else ())
        grant=w.issue('a','site','pool',dict(key=1,share_a=0,share_b=0,reserve=2,decision=1,fund=2),
                      allowed=b.made and w.has('share_a'),seen=(b.at,) if b.made else ())
        if grant.made:
            w.issue('third','site','receive',dict(issue=1),seen=(grant.at,))
    return w.compare()


def transfer_veto(w,source,destination,witness):
    require(source!=destination and w.has(source) and not w.has(destination),'no veto custody')
    offer=w.issue(source,'office','assign')
    signed=w.issue(witness,'office','record',allowed=witness not in (source,destination),
                   seen=(offer.at,))
    if not signed.made:
        return False
    accepts=w.issue(destination,'office','accept',{source:0,destination:1},
                    seen=(offer.at,signed.at))
    return accepts.made


def exercise_veto(w,owner,amount):
    require(owner in ('board','council') and w.has(owner),'retired veto')
    return w.issue(owner,'office','decide',{'veto':amount})


def shift(w,enforce=True):
    view=w.compare()
    paths=view['routes']
    active='physical' in paths
    who='third' if w.has('record') else 'new'
    sign=w.issue(who,'site','request',allowed='entry' in paths)
    available=w.values.get('reserve',0)
    credit='credited' in paths
    service=w.issue('a','site','cover',dict(reserve=available-1,used=w.values.get('used',0)+1),
                    (('a','CARE_MIN',30),),allowed=active and sign.made,
                    seen=(sign.at,) if sign.made else ())
    record=w.issue('desk','office','credit',dict(issue=0,paid=w.values.get('paid',0)+1),
                   (('fund','LOCAL_CURRENCY_MINOR',1),),allowed=service.made and credit,
                   seen=(service.at,) if service.made else ())
    if service.made and not record.made:
        w.issue('a','desk','absorb',dict(unpaid=w.values.get('unpaid',0)+30),
                (('a','UNPAID_MIN',30),),seen=(service.at,))
    fine=w.issue('board','office','fine',dict(arrears=1),((who,'LOCAL_CURRENCY_MINOR',1),),
                 allowed=enforce and service.made and not record.made and w.has('rule'))
    w.compare()
    return dict(entry=sign.made,performed=service.made,credit=record.made,
                unpaid=w.values.get('unpaid',0),fine=fine.made)


def renew(w,contributor=True):
    qty=w.values.get('used',0)
    ok='renew' in w.compare()['routes'] and contributor and qty>0 and w.values['fund']>=qty
    event=w.issue('b','site','replenish',dict(reserve=w.values.get('reserve',0)+qty,
                  fund=w.values.get('fund',0)-qty,used=0),
                  (('b','UNIT',qty),),allowed=ok)
    if event.made and w.has('rule') and w.has('paid'):
        w.issue('board','office','issue',dict(issue=1),seen=(event.at,))
    return w.compare()
