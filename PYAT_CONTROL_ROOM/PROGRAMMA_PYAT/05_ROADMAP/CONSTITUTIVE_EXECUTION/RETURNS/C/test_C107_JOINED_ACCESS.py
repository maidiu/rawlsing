from itertools import product
from random import Random
from types import SimpleNamespace as N
import pytest
from C107_JOINED_ACCESS import AccessHold,direct_admission,_combine,_scope_transport
from C106_ROLE_ACCESS_RELATIONS import _project
from C105_CORRELATED_ACCESS import _join


def test_three_valued_conjunction_includes_future_known_decisions():
    for a,b in product((None,False,True),repeat=2):
        for t,u in product((4,5),repeat=2):
            rows=(N(admitted=a,admission_known_at=t),N(admitted=b,admission_known_at=u))
            x,y=(a if t<=4 else None,b if u<=4 else None)
            expected=False if x is False or y is False else None if x is None or y is None else True
            value,known=direct_admission(rows,4)
            assert value is expected and known<=4
    assert direct_admission((N(admitted=True,admission_known_at=1),N(admitted=True,admission_known_at=3)),4)==(True,3)


def test_distinct_institutional_permissions_on_one_physical_activity():
    c=('labor',6,'worker','same-bearer');w=('work',*c);h=('home',*c)
    before={w:None,h:None}
    parts={'shared':(('work',(c,)),('home',(c,))),'work-only':(('work',(c,)),),'home-only':(('home',(c,)),)}
    with pytest.raises(AccessHold):_combine(parts,{},before)
    with pytest.raises(AccessHold):_combine(parts,{'shared':('work',)},before)
    expected,req=_combine(parts,{'shared':('work','home')},before)
    assert expected==dict.fromkeys(parts) and set(req['shared'])=={w,h}
    scoped={('scope',k):v for k,v in req.items()}
    groups,n=_project(scoped,before,before,4)
    assert n==4 and len(groups)==1
    g,rows=groups[0];actual={tuple(dict(zip(g,row))[('scope',k)] for k in parts) for row in rows}
    assert actual=={(a and b,a,b) for a,b in product((False,True),repeat=2)}
    groups,_=_project(scoped,before,{**before,w:False},2)
    g,rows=groups[0];assert {tuple(dict(zip(g,row))[('scope',k)] for k in parts) for row in rows}=={(False,False,b) for b in (False,True)}
    after={w:False,h:None};expected,req=_combine(parts,{'shared':('work','home')},after)
    assert expected=={'shared':False,'work-only':False,'home-only':None} and set(req)=={'home-only'}


def test_scope_transport_requires_exact_bijection_not_row_order():
    def case(scope,law):return N(field=N(scope=scope),recipes=(law,),rules=('gate',law))
    a,b=case('old-a',1),case('old-b',2);x,y=case('new-a',1),case('new-b',2)
    old=((a,('origin-a',)),(b,('origin-b',)));new=((y,('origin-b',)),(x,('origin-a',)))
    assert _scope_transport(old,new)=={'old-a':'new-a','old-b':'new-b'}
    for wrong in (new[:1],(*new,(case('new-c',1),('origin-a',))),((x,('origin-b',)),(y,('origin-a',)))):
        with pytest.raises(AccessHold):_scope_transport(old,wrong)


def test_joined_projection_against_exhaustive_component_cell_oracle():
    rng=Random(107);cells=tuple(('p',6,'r',str(i)) for i in range(3))
    before={(c,*k):None for c in ('a','b') for k in cells}
    for trial in range(80):
        parts={str(i):tuple((c,tuple(k for k in cells if rng.randrange(2)) or (cells[0],)) for c in ('a','b') if i==0 or rng.randrange(2)) for i in range(4)}
        parts={k:v or (('a',(cells[0],)),) for k,v in parts.items()}
        shared={k:tuple(c for c,_ in v) for k,v in parts.items() if len(v)>1}
        _,req=_combine(parts,shared,before);req={('scope',k):v for k,v in req.items()}
        after={k:rng.choice((None,None,True,False)) for k in before};free=tuple(k for k in after if after[k] is None)
        oracle=set()
        for bits in product((False,True),repeat=len(free)):
            d={**after,**dict(zip(free,bits))};oracle.add(tuple(all(d[k] for k in req[g]) for g in sorted(req)))
        groups,_=_project(req,before,after,4096)
        cubes=_join((0,),tuple(((),g,tuple(((),r) for r in rows)) for g,rows in groups),{},({},),4096)
        assert {tuple(dict(c)[g] for g in sorted(req)) for _,c in cubes}==oracle


def test_incumbent_conjunction_preserves_physical_cost_and_distinct_standing():
    from dataclasses import replace
    from mastra.field import Activity
    from C74_INTERPENETRATION import _conjoin
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    a=Activity('work',6,('worker',),'first',uses={'hours':2},yields={'cash':3},
               requires={'@C74:a':1},burdens={'worker':2},veto=('firm',),admitted=None)
    b=replace(a,source='second',requires={'@C74:b':1},veto=('office',),admitted=True)
    j=_conjoin((a,b),4)
    assert j.admitted is None and j.uses=={'hours':2} and j.yields=={'cash':3} and j.burdens=={'worker':2}
    assert j.requires=={'@C74:a':1,'@C74:b':1} and j.veto==('firm','office')
    assert _conjoin((a,replace(b,admitted=False)),4).admitted is False
    assert _conjoin((replace(a,admitted=True),b),4).admitted is True
    assert _conjoin((replace(a,admitted=True),replace(b,admitted=False,admission_known_at=5)),4).admitted is None
    with pytest.raises(DiscoveryHold):_conjoin((a,replace(b,uses={'hours':3})),4)


def test_composed_joined_access_revision_preserves_historical_support():
    from dataclasses import replace
    from mastra.families import match
    from C35_TARGET_FAMILY import capture
    from C74_INTERPENETRATION import compose
    from C73_RELATIONAL_POSITIONS import fields
    from C93_SITUATED_OPPORTUNITIES import prepare as opportunities,dependencies as root_dependencies
    from C94_SITUATED_REPRODUCTION import prepare as courses,receive as position_receive,dependencies as course_dependencies
    from C95_SITUATED_ACCESS_REVISION import Answer,Batch,prepared_dependencies,resolve
    from C97_SITUATED_PARTICIPATION import Condition,Search,prepare as scientific,receive,dependencies
    from C75_PARTICIPATION_BRIDGE import prepare as bridge_prepare
    from C80_COMMON_COHORT_CONTRAST import Comparison,Query
    from C102_COHORT_DISTRIBUTION import Request as Distribution
    from C103_CONDITIONAL_COHORT import Request as Conditional
    from C104_JOINT_INQUIRY import Inquiry,Question,Receipt
    from C107_JOINED_ACCESS import prepare,read,revised_components,recompose
    from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture
    from test_C75_PARTICIPATION_BRIDGE import target
    s,ad=fixture(None);root=s.root;old=compose(root,admitted=ad);case,=old.cases
    assert 'common-work:other' in case.field.unknown
    s=replace(s,needs=s.needs[2:3]);ad=(*ad,s);p=courses(s,admitted=ad);ad=(*ad,*course_dependencies(p))
    study,_=target();snap=capture(study);axes={a.name:a for a in snap.axes}
    conditions=tuple(Condition(k,'assist',role,7,7,(bearer,),match(**{axis:'1'}),((axis,axes[axis].ref,axes[axis].reading),),'independent condition','work')
                     for k,role,bearer,axis in (('elder','beneficiary','work:elder','B'),('other','worker','other','A')))
    s=Search(p,snap,conditions,1,(('A',),('B',),('A','B')),((),),'one cohort');ad=(*ad,snap,*conditions,s)
    q=scientific(study,s,admitted=ad);ad=(*ad,*dependencies(q));i=receive(study,q,admitted=ad,warrant='source correspondence');ad=(*ad,i)
    b=bridge_prepare(study,i,admitted=ad);ad=(*ad,b,*(m for _,_,m in b.correspondence))
    pos=position_receive(p,admitted=ad,withdrawals=((),),warrant='material inquiry');query=Query('elder',('elder',),1,(),'same cohort')
    comp=Comparison(b,(query,),'one law');base=Distribution(comp,pos,'joined support');conditional=Conditional(base,'fixed constitution')
    questions=(Question('A','empirical',('A',),'independent marginal offer'),
               Question('AB','empirical',('A','B'),'independent joint offer'),
               Question('work-other','access',(case.field.scope,'common-work:other'),'independent access question'),
               Question('household-other-care','access',(case.field.scope,'household:care:other:elder'),'independent access question'))
    inquiry=Inquiry(conditional,questions,'bounded joint inquiry')
    ad=(*ad,pos,query,comp,base,conditional,*questions,inquiry)
    answer=Answer('labor',6,'worker','other',False,'independent dated denial','work institution only')
    batch=Batch(root.components[0].terminal,(answer,),'exact work access evidence');ad=(*ad,answer,batch)
    prepared=prepare(study,inquiry,admitted=ad,batches=(('work',batch),));ad=(*ad,prepared,*prepared.relations)
    out=read(study,prepared,admitted=ad);assert out.cubes
    assert all(dict(c)[(case.field.scope,'common-work:other')] is False for _,c in out.cubes)
    assert {dict(c)[(case.field.scope,'household:care:other:elder')] for _,c in out.cubes}=={False,True}
    rev=dict(prepared.revisions)['work'];ad=(*ad,*prepared_dependencies(rev));after=opportunities(rev.search,admitted=ad);ad=(*ad,*root_dependencies(after));r=resolve(rev,after,admitted=ad);ad=(*ad,r)
    regenerated=(('work',after),);warrant='independently received component'
    components=revised_components(study,prepared,regenerated,admitted=ad,warrant=warrant);ad=(*ad,*components,*(x.terminal for x in components))
    maps=tuple(_scope_transport(fields(a.terminal,admitted=ad),fields(b.terminal,admitted=ad)) for a,b in zip(root.components,components))
    rows=tuple(replace(row,choices=tuple(replace(q,scope=m[q.scope]) for q,m in zip(row.choices,maps))) for row in root.historical_compatibility.rows)
    relation=replace(root.historical_compatibility,rows=rows,warrant='independently readmitted transported origin support')
    candidate=replace(root,components=components,historical_compatibility=relation,warrant='independently readmitted join');ad=(*ad,relation,candidate)
    final=recompose(study,prepared,regenerated,candidate,admitted=ad,warrant=warrant).cases[0]
    assert final.field.rules.keys()==case.field.rules.keys() and final.field.rules['common-work:other'].admitted is False
    assert 'household:care:other:elder' in final.field.unknown
    assert tuple(tuple((q.lineage,q.terminal_state) for q in row.choices) for row in final.origins)==tuple(tuple((q.lineage,q.terminal_state) for q in row.choices) for row in case.origins)
    with pytest.raises(AccessHold):recompose(study,prepared,regenerated,candidate,admitted=tuple(x for x in ad if x!=relation),warrant=warrant)
    # C108 replays existing owners with explicit staged admission, never
    # automatically adds derived objects to the supplied admission inventory.
    from C108_RECONSTRUCTION import Plan,advance
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    plan=Plan(prepared,regenerated,candidate,warrant);ad=(*ad,plan)
    with pytest.raises(AccessHold):advance(study,plan,admitted=tuple(x for x in ad if x!=plan))
    stages=[]
    for _ in range(10):
        step=advance(study,plan,admitted=ad)
        if not step.pending:break
        assert step.state not in stages and all(x not in ad for x in step.pending)
        stages.append(step.state);ad=(*ad,*step.pending)
    assert step.state in ('COMPLETE_BOUNDED_CORRELATED_INQUIRY','COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER')
    assert step.inquiry.base.base.position.terminal==candidate
    assert step.audit and step.audit[1]<step.audit[0] and step.audit[4]<=step.audit[3]
    assert step.result.selected is None and step.result.probability is None
    with pytest.raises((AccessHold,DiscoveryHold)):advance(study,plan,admitted=tuple(x for x in ad if x!=answer))
    # C110: use actual joined owners, a same-frame additive empirical
    # constraint, and prior receipts carried or discharged by C95 revision.
    from fractions import Fraction as F
    from C110_JOINT_REGENERATION import Plan as JointPlan,advance as joint_advance,JointHold
    revised_study,_=target((F(0),));revised_snapshot=capture(revised_study)
    receipts=(Receipt(inquiry,questions[0],((('0',),1),(('1',),1)),'independent marginal count','exact marginal receipt'),
              Receipt(inquiry,questions[2],False,'independent earlier direct answer','exact denied access receipt'),
              Receipt(inquiry,questions[3],True,'independent earlier direct answer','exact granted access receipt'))
    joint=JointPlan(plan,revised_snapshot,receipts,'independent joint revision');ad=(*ad,revised_snapshot,*receipts,joint)
    stages=[]
    for _ in range(30):
        outcome=joint_advance(study,revised_study,joint,admitted=ad)
        if not outcome.pending:break
        assert outcome.state not in stages and all(x not in ad for x in outcome.pending)
        stages.append(outcome.state);ad=(*ad,*outcome.pending)
    assert outcome.state in ('COMPLETE_BOUNDED_CORRELATED_INQUIRY','COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER')
    assert outcome.discharged==((receipts[1],False),) and len(outcome.carried)==2
    assert outcome.empirical_step.audit[1:3]==(2,1)
    assert outcome.audit[3][1]==outcome.audit[3][2]
    assert outcome.empirical_step.result.selected is None
    with pytest.raises(JointHold):joint_advance(study,revised_study,joint,admitted=tuple(x for x in ad if x!=receipts[0]))
    wrong=replace(receipts[1],value=True);conflict=replace(joint,receipts=(receipts[0],wrong,receipts[2]))
    bad=joint_advance(study,revised_study,conflict,admitted=(*ad,wrong,conflict))
    assert bad.state=='INCONSISTENT_ACCESS_RECEIPT' and bad.conflicts==((wrong,False),)
