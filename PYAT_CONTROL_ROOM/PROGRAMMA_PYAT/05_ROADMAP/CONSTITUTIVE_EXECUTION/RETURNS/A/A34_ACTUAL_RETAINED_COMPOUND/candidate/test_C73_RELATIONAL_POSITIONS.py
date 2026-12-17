from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import Opportunity,Schedule,DiscoveryHold
from C69_CONTROL_CONSTITUTION import GateBinding,Constitution
from C72_HISTORICAL_FORMATION import discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent,Claim,PositionIntent,fields,read
from test_C72_HISTORICAL_FORMATION import fixture


def test_historical_constraint_filters_terminal_family_and_exposes_joint_conflict():
    pytest.importorskip('z3');pytest.importorskip('mastra.field')
    h,ad=fixture()
    # Last date has same incomplete evidence as middle. Zero admitted changes
    # preserves first date's law without asserting that historical stasis occurred.
    end=replace(h.epochs[1],tick=2);h=replace(h,epochs=(h.epochs[0],end),max_changes=0)
    ad=(*ad,end,h);f=discover_history(h,admitted=ad);assert f.path_count==1
    m,gs=f.discoveries[-1]
    p=m.premise
    work=Opportunity('work-6','work',6,('worker','firm'),(),'production',burdens=(('worker',1),))
    care=Opportunity('care-7','care',7,('worker','child'),(),'reproduction',burdens=(('worker',2),))
    other=Opportunity('care-8','care',8,('worker','elder'),(),'elder reproduction')
    s=Schedule(p,'future',(('care-hours',0),),(work,care,other),'bounded shared stock')
    b=GateBinding(gs[0],work.key,5,'office','explicit prospective authorization')
    c=Constitution(m,s,(b,),'conditional constitution')
    t=TerminalIntent(f,c,'explicit carry of last dated modeled law');ad=(*ad,f,m,*gs,work,care,other,s,b,c,t)
    fs=fields(t,admitted=ad);assert len(fs)==1
    a=Claim('child-care','child',((care.key,),),'reproduction demand')
    z=Claim('elder-care','elder',((other.key,),),'reproduction demand')
    i=PositionIntent(t,(a,z),((),('firm',),('union',)),'same account and competing needs');ad=(*ad,a,z,i)
    out=read(i,admitted=ad);case,=out.cases;base,firm,union=case.coalitions
    assert out.state=='COMPLETE_BOUNDED_RELATIONAL_SUPPORT' and base.capacity==(1,1)
    assert base.maximal_guaranteed==( ('child-care',),('elder-care',) )
    assert base.minimal_conflicts==( ('child-care','elder-care'), )
    assert firm.blocked_claims==union.blocked_claims==('child-care','elder-care')
    assert base.positions[0].cuts==( ('firm',),('union',) )
    route,=base.positions[0].routes
    assert ('care-hours',2,2) in route.gross and route.burdens==( ('worker',3), )
    assert read(i,admitted=ad,subset_budget=1).state=='UNSEARCHED'
    with pytest.raises(DiscoveryHold):read(i,admitted=tuple(x for x in ad if x!=h.epochs[0].ledgers[0]))
