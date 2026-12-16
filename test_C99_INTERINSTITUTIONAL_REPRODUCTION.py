from dataclasses import replace
from itertools import product
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import fields,read as positions
from C74_INTERPENETRATION import Component,IdentityMap,SharedAuthority,OriginChoice,JointOrigin,HistoricalCompatibility,JoinIntent,compose
from C93_SITUATED_OPPORTUNITIES import prepare as opportunities,receive as root_receive,dependencies as root_dependencies
from C94_SITUATED_REPRODUCTION import Continuity,prepare,receive,dependencies
from C99_INTERINSTITUTIONAL_REPRODUCTION import Stage,Need,Search
from C98_SITUATED_RETAINED_FAMILY import Search as Retained,prepare as retained_prepare,dependencies as retained_dependencies,bind,read,bound_dependencies
from test_C93_SITUATED_OPPORTUNITIES import fixture as root_fixture
from test_C98_SITUATED_RETAINED_FAMILY import controlled


def fixture(other_available=True):
    s,ad=root_fixture(other_available);components=[];points=[];acts=set()
    for name in ('work','household'):
        local=replace(s,edition=name);ad=(*ad,local);p=opportunities(local,admitted=ad);ad=(*ad,*root_dependencies(p))
        root=root_receive(p,admitted=ad,warrant='independent local constitution');ad=(*ad,root)
        pairs=[]
        for a,o in p.assignments:
            if a.template=='labor':key='common-work:'+dict(a.roles)['worker'];acts.add(key)
            else:key=name+':care:'+dict(a.roles)['worker']+':'+dict(a.roles)['beneficiary']
            pairs.append((o.key,key))
        party={v for o in root.constitution.schedule.opportunities for v in (*o.parties,*o.veto)}|{'company','collective','office'}
        m=IdentityMap(name,(('new-hours','common-hours'),),tuple(pairs),tuple((v,v if v not in ('child','elder') else name+':'+v) for v in sorted(party)),
                      (('worker','worker'),('other','other')),'independent physical and continuing bearer identity')
        c=Component(root,m);components.append(c);ad=(*ad,m,c)
        case,=fields(root,admitted=ad);points.append(tuple(OriginChoice(case[0].field.scope,o.lineage,v) for o in case[1] for v in o.terminal_states))
    relation=HistoricalCompatibility(tuple(JointOrigin((a,b)) for a,b in product(*points) if a.lineage==b.lineage),'bounded common historical support')
    qs=tuple(SharedAuthority(k,('work','household'),'both institutional permissions required for one physical act') for k in sorted(acts))
    j=JoinIntent('joint','reproduction',4,tuple(components),None,'independent common physical field',qs,relation);ad=(*ad,relation,*qs,j)
    labor=Stage((('work','labor','worker'),('household','labor','worker')),6,6,'one physical livelihood act across institutions')
    care=Stage((('household','assist','worker'),),7,7,'household reproduction');same=Continuity(0,1,'worker','worker',True,'continuing common bearer')
    a=Need('work-care','worker',(labor,care),(same,),'independently warranted worker reproduction')
    b=Need('child','household:child',(Stage((('household','assist','beneficiary'),),7,7,'household care'),),(),'independent child need')
    c=Need('elder','work:elder',(Stage((('work','assist','beneficiary'),),7,7,'workplace care'),),(),'independent elder need')
    d=Need('absent','unserved',(care,),(),'independent absent need')
    q=Search(j,(a,b,c,d),'complete bounded modeled interinstitutional reproductive courses')
    return q,(*ad,labor,care,same,a,b,c,d,*b.stages,*c.stages,q)


def test_cross_field_claims_use_common_bearer_shared_act_and_one_resource():
    q,ad=fixture();p=prepare(q,admitted=ad)
    assert p.absent==('absent',) and tuple(len(x.alternatives) for x in p.claims)==(2,1,2,0)
    assert all(path[0]=='common-work:worker' and path[1].startswith('household:care:worker:') for path in p.claims[0].alternatives)
    full=(*ad,*dependencies(p));i=receive(p,admitted=full,withdrawals=((),('company',)),warrant='joint modeled reproductive positions');full=(*full,i)
    case,=positions(i,admitted=full).cases;baseline,withdrawn=case.coalitions
    assert baseline.capacity==(2,2) and baseline.blocked_claims==('absent',)
    assert ('child','elder') in baseline.minimal_conflicts and withdrawn.capacity==(0,0)
    assert case.historical_states==compose(q.root,admitted=ad).cases[0].origins
    route=baseline.positions[0].routes[0];assert ('common-hours',2,2) in route.gross
    assert ('worker',3) in route.burdens
    with pytest.raises(DiscoveryHold):positions(i,admitted=tuple(x for x in full if x!=q.root.components[1].identities))
    assert prepare(q,admitted=ad,node_budget=1).state=='UNSEARCHED'


def test_joined_retained_course_family_and_crosswalk_revocation(monkeypatch):
    q,ad=fixture();p=prepare(q,admitted=ad);ad=(*ad,*dependencies(p));s,f,r,calls=controlled(monkeypatch)
    t=Retained(p,'work-care','query','receipt',('0','0'),'independent cross-institutional claimant correspondence','slice',(),((),('company',)),'bounded retained family')
    ad=(*ad,t);v=retained_prepare(t,admitted=ad);ad=(*ad,*retained_dependencies(v));b=bind(s,f,v,admitted=ad);full=(*ad,*bound_dependencies(b))
    out=read(s,f,b,admitted=full);assert len(out.results)==4 and len(calls)==4 and s.calls==0
    assert all(c.material.state==('BLOCKED_IN_MODEL' if w else 'FEASIBLE') for _,w,x in out.results for c in x.cases)
    assert all(len(c.origins)==2 for _,_,x in out.results for c in x.cases)
    with pytest.raises(DiscoveryHold):read(s,f,b,admitted=tuple(x for x in full if x!=q.root.historical_compatibility))
