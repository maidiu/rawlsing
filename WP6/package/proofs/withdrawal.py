"""Independent bit-mask oracle and identity-controlled residuals."""
from itertools import combinations,product
from dataclasses import replace
from cei_wp5.solver import Plan,Problem,frontier,solve
from cei_wp5.apparatus import Warrant,residual,bind,CASH
from cei_wp5.fields import Field
from .fixtures import check,refuse,attest,digest


def brute(p):
    names=p.controllers
    n=len(names)
    def feasible(s,off):
        return all(x not in off for x in s.live) and all(x in off for x in s.absent)
    allsets=[frozenset(k for j,k in enumerate(names) if mask>>j&1) for mask in range(2**n)]
    stop={c for c in allsets if not any(feasible(s,c) for s in p.opposed)}
    select={c for c in stop if any(feasible(s,c) for s in p.protected)}
    def mins(t):
        out=[]
        for c in sorted(t,key=len):
            if not any(v<c for v in out):
                out.append(c)
        return set(out)
    full=frozenset(names)
    corrections=mins({full-c for c in allsets if c not in stop}) if full in stop else set()
    return mins(stop),mins(select),corrections


def run():
    a,b='a','b'
    w=Field('P1',())
    records=tuple(Warrant(x,x,a if i%2==0 else b,1,6,'joint')
                  for i,x in enumerate(('stock','party','action','burden')))
    keys=[r.local for r in records]
    for bad in (records[:-1],records+(replace(records[0],controller=b),),
                records+(replace(records[0],first=7),),records+(replace(records[0],thing='other'),)):
        refuse(lambda:bind(bad,3,keys))
    cut=w.issue(a,'desk','commit',{'outstanding':1},(('stock',CASH,1),))
    event=w.events[-1]
    stock=(('stock',CASH,3),)
    legs=((event,'stock',CASH,1),)
    live=Plan('both',(a,b),debit=((('joint','stock'),CASH,2),))
    B=Plan('B',(b,))
    A=Plan('A',(a,))
    refuse(lambda:residual(w,3,records,keys,stock,(),(live,),(B,)))
    c=residual(w,3,records,keys,stock,legs,(live,),(B,))
    pre=w.head
    d=replace(c,opposed=(A,B),protected=(replace(B,name='keep'),))
    arms=dict(conjunction=solve(c),disjunction=solve(d),restricted=solve(d,(a,)),
              empty=solve(d,()),impossible=solve(replace(c,opposed=())),
              conflict=solve(replace(c,premises=(('x',1),('x',2)))))
    check(arms['conjunction']['blocking']==[(a,),(b,)] and
          arms['conjunction']['selective']==[(a,)] and
          arms['disjunction']['blocking']==[(a,b)] and not arms['disjunction']['selective'] and
          arms['disjunction']['tested']==4,'logic')
    for key in ('restricted','empty','conflict','impossible'):
        z=arms[key]
        check(not z['blocking'] and not z['global_exhaustion'] and z['blocking_status']=='UNKNOWN',key)
    check(arms['restricted']['tested']==2 and arms['empty']['tested']==1,'termination')
    for i,x in enumerate((A,B),1):
        protected=replace(x,name='keep')
        arms['form'+str(i)]=solve(replace(c,form=str(i),opposed=(x,),protected=(protected,)))
    check(all(not arms[k]['selective'] for k in ('form1','form2')) and
          arms['form1']['blocking']!=arms['form2']['blocking'],'cross-form')
    def r(x,y):
        return (('x','meal','KCAL',x),('y','shift','CARE_MIN',y))
    protected=(replace(B,reserve=r(4,1)),Plan('alt',(b,),reserve=r(1,4)),
               Plan('inferior',(b,),reserve=r(1,1)),Plan('pool',(),(a,b),reserve=r(5,1)),
               Plan('aid',(),(a,b),reserve=r(2,3)))
    regime=replace(c,opposed=(replace(B,name='loss'),),protected=protected)
    z=arms['regime']=solve(regime)
    check(z['blocking']==[(b,)] and z['selective']==[(a,b)] and
          z['baseline']['protected']==['B','alt'] and z['witnesses'][-1]['frontier']==['aid','pool'],
          'collective substitute')
    check(len(frontier((protected[0],Plan('other',reserve=(('z','meal','KCAL',1),)))))==2,
          'unlike needs')
    factors=((('x','y'),((0,1),(1,0))),(('y',),((1,),)))
    arms['bag_ok']=solve(replace(c,opposed=(replace(live,factors=factors),)))
    arms['bag_reject']=solve(replace(c,opposed=(replace(live,factors=factors+((('x',),((1,),)),)),)))
    check(arms['bag_ok']['max_bag_cells']==4 and arms['bag_reject']['invalid'],'elimination')
    arms['bag_cap']=solve(replace(c,protected=(Plan('P',factors=((tuple(range(17)),()),)),)))
    arms['time_cap']=solve(d,budget_ms=0)
    arms['scope_cap']=solve(replace(d,controllers=(a,b)+tuple(map(str,range(19)))))
    arms['output_cap']=solve(c,cap=1)
    for key in ('bag_cap','time_cap','scope_cap','output_cap'):
        check(arms[key]['reason'] and not arms[key]['global_exhaustion'],key)
    check(len(arms['output_cap']['witnesses'])==1,'lost witness')
    large=tuple('v%02d'%i for i in range(16))
    many=Problem(pre,large,(),tuple(Plan(str(i),large[i:i+2]) for i in range(0,16,2)),(Plan('P'),))
    arms['default_cap']=solve(many)
    limited=arms['default_cap']
    check(len(limited['witnesses'])==128 and limited['reason']=='cut output' and
          not limited['global_exhaustion'] and limited['remaining']['stop']>limited['tested'],'128 cap')
    audit=[]
    for k in range(1,13):
        names=tuple('v%02d'%i for i in range(k))
        for stride in (1,2,3):
            plans=tuple(Plan('o'+str(i),names[i:i+stride]) for i in range(0,k,stride))
            p=Problem(pre,names,(),plans,(Plan('p',names[:1]),Plan('s',(),names[:2])))
            cert=solve(p)
            actual=tuple(set(map(frozenset,cert[key])) for key in ('blocking','selective','corrections'))
            check(cert['global_exhaustion'] and cert['tested']==2**k and actual==brute(p),(k,stride))
            audit.append((k,stride,cert['tested'],digest(cert)))
    # Opposed routes may themselves reappear after a joint withdrawal.
    restored=replace(regime,opposed=regime.opposed+(Plan('substitute',(),(a,b)),))
    arms['opposed_reentry']=solve(restored)
    check(arms['opposed_reentry']['blocking']==[(b,)] and
          not arms['opposed_reentry']['selective'],'opposed restoration')
    check(pre==w.head,'withdrawal changed past')
    w.issue(b,'desk','commit',dict(outstanding=0),(('stock',CASH,1),))
    later=residual(w,4,records,keys,stock,legs+((w.events[-1],'stock',CASH,1),),(live,),(B,))
    check(solve(later)['invalid'] and later.version!=c.version and c.stock[0][-1]==2,'spent stock')
    return dict(arms=arms,exhaustive=audit,versions=[c,later],seal=attest(w))
