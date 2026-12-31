"""Public commitments and multi-sorted inquiries. Only engagements move a balance."""
from dataclasses import dataclass
from astra_wp4 import digest
from dunya_wp4.world import route,scene
from dunya_wp4.ledger import require, Ledger
from .fields import Field,Relation
from .solver import Problem

CASH='LOCAL_CURRENCY_MINOR'
CARE='CARE_MIN'


@dataclass(frozen=True)
class Warrant:
    local: str
    thing: str
    controller: str
    first: int
    last: int
    contest: str


def bind(warrants,at,keys):
    """Fail closed on missing, disputed or expired equivalence."""
    ids={}
    owners={}
    for w in warrants:
        require(w.thing and w.controller and w.contest and w.first<=at<=w.last,'suspended date or identity')
        obj=(w.contest,w.thing)
        require(ids.setdefault(w.local,obj)==obj and
                owners.setdefault(obj,w.controller)==w.controller,'suspended conflict')
    require(set(keys)<=ids.keys(),'suspended unbound')
    return ids,owners


def residual(w,at,warrants,keys,stocks,obligations,opposed,protected):
    ids,owners=bind(warrants,at,keys)
    remaining={}
    for local,unit,qty in stocks:
        key=ids[local],unit
        require(type(qty) is int and qty>=0 and key not in remaining,'duplicate stock')
        remaining[key]=qty
    # Every debit on a bound account must be accounted for, including commitments
    # recorded under another local name for the same warranted stock.
    settled=[(e.at,k,u,n) for e in w.events for k,u,n in e.legs
             if k in ids and (ids[k],u) in remaining]
    require(sorted(settled)==sorted((e.at,k,u,n) for e,k,u,n in obligations),'prefix coverage')
    for event,local,unit,n in obligations:
        require(event in w.events and event.surface[3] and (local,unit,n) in event.legs,
                'unsettled commitment')
        key=ids[local],unit
        require(remaining[key]>=n,'prefix shortfall')
        remaining[key]-=n
    require(len(set((e.at,k,u) for e,k,u,n in obligations))==len(obligations),'duplicate commitment')
    version=digest((w.head,at,warrants,stocks,obligations))
    return Problem(version,tuple(sorted(set(owners.values()))),
        tuple(sorted((thing,u,n) for (thing,u),n in remaining.items())),opposed,protected,
        tuple(sorted(ids.items())))


def collide(w,left,right,when,stock,need,claim,renewal,account=CASH):
    ids,_=bind((left,right),when,(left.local,right.local))
    require(ids[left.local]==ids[right.local] and left.local!=right.local,'no common stake')
    book=Ledger([('pool',account,stock),('crew.free',CARE,need)])
    invite=w.issue('registry','cut','offer',dict(capacity=stock))
    evidence=[]
    for who,draw in ((left.local,claim),(right.local,need)):
        asked=(('pool',who,account,draw),)
        available=book.balances['pool',account]
        observed=(invite.at,account,stock,draw)
        s=w.issue(who,'cut','draw',dict(capacity=available-draw),((who,account,draw),),
                  allowed=book.can(asked),seen=(invite.at,))
        if s.made:
            book.post(s.at,asked)
        net=book.balances[who,account]
        short=draw-net
        labor=min(need,short)
        if labor:
            t=w.issue('crew','cut','replace',legs=(('crew',CARE,labor),))
            if t.made:
                book.post(t.at,[('crew.free','crew.used',CARE,labor)])
        rows={}
        for horizon,cycles in (('acute',1),('budget_cycle',4),('long_horizon',12)):
            # Finite renewal capacity limits repeated use, and substitution consumes time.
            carried=min(net*cycles,net+renewal*(cycles-1))
            forgone=cycles*draw-carried
            rows[horizon]=dict(continuation_gain=(who,account,carried),
                continuation_cost=('pool',account,carried),
                intervention_gain=('pool',account,net),intervention_cost=('crew',CARE,labor),
                cultivation_returns=(who,account,carried-net),
                appropriation_of_exercise=(who,account,net),
                autonomous_use_cost=(who,CARE,forgone),
                bilateral_withdrawal=((who,account,carried),('crew',CARE,labor*cycles)),
                strategic_change=(who,account,carried-draw*cycles),
                reverse_dependency=('pool',CARE,max(0,forgone-need)))
        evidence.append(dict(who=who,observed=observed,settled=(available,net,short),accounts=rows))
    return dict(cut=when,object=ids[left.local],warrants=(left,right),participants=evidence,
                remaining=w.values['capacity'],transfers=book.journal)


def cleavage(w,A,B,grant):
    union=sorted(set(A)|set(B))
    seats=Ledger([('patron',CASH,grant)])
    for i,person in enumerate(union):
        pool=seats.balances['patron',CASH]
        dividend=w.issue('patron','desk','release',{'D2.'+person:1},allowed=pool>0 and person in A)
        if dividend.made:
            seats.post(dividend.at,[('patron',person,CASH,1)])
            w.issue(person,'desk','accept',{'D4.'+person:1,'D5.'+person:1},seen=(dividend.at,))
    individual=[a for a in union if all(w.has(k+'.'+a) for k in ('D2','D4','D5'))]
    joint=[a for a in union if a not in individual]
    return dict(population=union,protected=individual,left=joint,rail=seats.journal,
                joint_cut=bool(set(A)&set(joint) and set(B)&set(joint)))


def demonstrate(w,reach,transfer,capacity,external=0,loss=0):
    evidence=[]
    def mark(event,*details):
        if event and event.made:
            evidence.append((event.at,event.actor,event.words,details))
            return True
        return False
    result=w.issue('a','one','build',dict(lots=3))
    if mark(result):
        maintained=w.issue('b','one','retain',dict(held=3-loss),seen=(result.at,),allowed=loss<3)
        if mark(maintained):
            audit=w.issue('clerk','one','log',dict(withheld=external),seen=(maintained.at,))
            if mark(audit,external):
                access=max(0,w.values['held']-external)
                test=w.issue('b','one','use',dict(usable=access),allowed=access>0)
                mark(test,access)
    origin=digest(w.events[:2])
    if len(evidence)==4:
        code='rota' if transfer else 'slogan'
        carrier=w.issue('c','one',code,seen=(test.at,))
        if mark(carrier):
            reach_event=w.issue('c','two',code,seen=(carrier.at,),allowed=reach)
            if mark(reach_event):
                # A carrier can demonstrate a sequence or simply repeat a word.
                for j in range(2):
                    items=('post'+str(j),'cover'+str(j))
                    v=route('practice',items,1)
                    v=w.see(v,(reach_event.at,))
                    s=w.act('d',v,allowed='rota' in reach_event.words)
                    w.settle(s)
                trial=w.act('d',scene('practice',('ask','show')))
                w.settle(trial)
                if mark(trial):
                    tool=w.issue('e','two','lend',dict(tool=capacity),allowed=capacity>=1)
                    if mark(tool):
                        actual=w.act('d',w.see(scene('practice',('turn','adapt')),(tool.at,)),
                                     allowed=w.has('tool'))
                        w.settle(actual,(('served',1),) if actual.made else ())
                        mark(actual)
    return dict(origin=origin,witnesses=evidence,internal_loss=loss,external=external,
                service=w.values.get('served',0),seal=w.seal())


STEPS=('Critique','Circulation','Recognition','Association','Organization','Reconstitution')


def funnel(w,population,slots,rights,omitted):
    risk=sorted(population)
    ledger=[]
    for stage in STEPS:
        alive=[]
        removed={}
        for a in risk:
            slack,material,credential,sponsor,demand,cost,translation,censor,recapture=population[a]
            tests={'Critique':(('time',slack>0),('material',material>=cost)),
                   'Circulation':(('censorship',not censor),('amplification',len(alive)<slots),
                                  ('demand',demand>=cost)),
                   'Recognition':(('credential',credential),('D7',sponsor and a not in omitted)),
                   'Association':(('translation',translation),),
                   'Organization':(('right',a in rights),),
                   'Reconstitution':(('recapture',not recapture),)}
            failed=[k for k,v in tests[stage] if not v]
            step=w.issue(a,'channel',stage,allowed=not failed)
            if step.made:
                alive.append(a)
            else:
                removed[a]=failed
        ledger.append(dict(stage=stage,risk=risk,through=alive,attrition=removed))
        risk=alive
    return dict(flow=ledger,rights=sorted(rights),instrument_omissions=sorted(omitted),
                exercised=risk,seal=w.seal())


def disruption(w,cover,staff=120,inspection=180,substitute=90):
    """Settle a physically complete alternative. The displaced activity stays with its bearer."""
    bypass=w.values['bypass']
    book=Ledger([('crew.free',CARE,staff),('local.free',CARE,cover),
                 ('replacement.free',CARE,substitute),('unit',CASH,1)])
    need=max(0,inspection-bypass)
    actor='local' if cover else 'replacement'
    offers=(('crew',min(staff,need)),(actor,max(0,need-staff)))
    delivered=0
    for a,minutes in offers:
        if not minutes:
            continue
        legs=[(a+'.free',a+'.used',CARE,minutes)]
        if a=='local':
            legs.append(('unit','local',CASH,1))
        act=w.issue(a,'roster','inspect',legs=((a,CARE,minutes),),allowed=book.can(legs))
        if act.made:
            book.post(act.at,legs)
            delivered+=minutes
    return dict(output=delivered+bypass,requirement=inspection,transfers=book.journal,
                displaced=book.balances['replacement.used',CARE],
                support=book.balances['local',CASH])


def inspection(w,bypass,free=120,required=180):
    demand=max(0,required-bypass)
    gap=max(0,demand-free)
    alternatives={}
    for who,supply in (('local',60),('replacement',90)):
        period=w.issue(who,'roster','bid',allowed=supply>=gap)
        if period.made:
            alternatives[who]=((who,CARE,gap),('crew',CARE,min(free,demand)))
    support=w.issue('desk','roster','support',dict(support=gap),allowed=gap>0 and 'local' in alternatives)
    made=w.act('local',scene('work',('inspection',)))
    w.settle(made)
    return dict(free=free,inspection=required,bypass=bypass,disruption=gap,paths=alternatives,
                support=support.made,skill=made.words)


def succession(offices,renewable,cost,exclusive,broker,withdraw=(),rail_open=True):
    """Contested authority is scoped to one service. No signature survives the closing event."""
    rules=[]
    for name in offices:
        clauses=tuple((k,1,None) for k in ('key.'+name,'fund.'+name,'reserve','permit.'+name))
        rules.append(Relation('exit.'+name,clauses,((name,CARE,30),)))
    w=Field('F',rules)
    w.issue('founder','office','organize',{'founder':1,'reserve':1,'means':len(offices),
            'authority':1,'fees':cost,'livelihood':0,'enforce':0})
    source=Warrant('prior','service','board',0,2,'joint')
    permits={a:Warrant(a,'service','board',1,3,'joint') for a in offices}
    bind((source,*permits.values()),1,('prior',*offices))
    for a in offices:
        if w.has('means') and w.has('authority'):
            key=w.issue('founder','office','transfer',{'means':w.values['means']-1,'key.'+a:1},
                        (('founder','UNIT',1),))
            w.issue(a,'office','accept',{'permit.'+a:1,'fund.'+a:1},seen=(key.at,))
    before=w.compare()
    if exclusive and w.has('fees'):
        grant=w.issue('board','office','license',{'enforce':1,'livelihood':1,'fees':cost-1,
                      'certificate':1},(('board',CASH,1),))
        for a in offices:
            w.issue('broker','office','exclude',{'permit.'+a:0},seen=(grant.at,),allowed=w.has('enforce'))
    close=w.issue('founder','office','close',dict(founder=0,authority=0,means=0))
    for a in withdraw:
        require(a in permits,'outsider')
        w.issue(a,'office','return',{'key.'+a:0,'fund.'+a:0})
    cut=w.compare()
    cycle=[]
    for i in range(2):
        routes=w.compare()['routes']
        for a in offices[i:]+offices[:i]:
            if 'exit.'+a in routes:
                service=w.issue(a,'site','supply',dict(reserve=0),routes['exit.'+a])
                cycle.append((a,service.at))
                other=next((name for name in offices if name!=a and w.has('fund.'+name)),a)
                w.issue(other,'site','refill',dict(reserve=1),((other,'UNIT',1),),
                        allowed=renewable and w.has('fund.'+other),seen=(service.at,))
                break
    rail=Ledger([('producer',CASH,8)])
    for who in ('outgoing',broker):
        e=w.issue(who,'port','clear',legs=(('producer',CASH,2),),
                  allowed=rail_open or who=='outgoing')
        if e.made:
            rail.post(e.at,[('producer',who,CASH,2)])
            rail.post(e.at,[(who,'external',CASH,2)])
    end=w.compare()
    return w,dict(before=before['routes'],exit=cut['routes'],renewed=end['routes'],cycle=cycle,
                  after=[e.surface[0] for e in w.events if e.at>close.at],
                  warrants=(source,*permits.values()),custody=w.values,extraction=rail.journal,external=rail.balances['external',CASH],
                  parity=w.comparisons,head=w.head)
