"""Execute C103/C101R together on a controlled source correspondence.
Historical discovery and C75 source admission are deliberately isolated.
"""
from fractions import Fraction as F
from types import SimpleNamespace as N
import pytest
import C103_CONDITIONAL_COHORT as conditional
import C75_PARTICIPATION_BRIDGE as bridge
import C101R_JOINT_DISTRIBUTION as material
from C73_RELATIONAL_POSITIONS import Claim, PositionIntent
from C97_SITUATED_PARTICIPATION import Prepared as Situated, Search
from C80_COMMON_COHORT_CONTRAST import Comparison, Query
from C102_COHORT_DISTRIBUTION import Request as Distribution
from mastra.field import Activity, Field
from mastra.families import Basis, Bound, match
from mastra.participation import Participation, Correspondence


@pytest.fixture
def fixture(monkeypatch):
    root = 'controlled root'
    courses = 'controlled derivation'
    acts = (Activity('work',1,('worker',),'work source',yields={'cash':1},burdens={'worker':1},veto=('firm',)),
            Activity('care',2,('worker',),'care source',uses={'cash':1},burdens={'worker':2},admitted=None),
            Activity('second',2,('other',),'second source',uses={'cash':1},burdens={'other':2},admitted=None))
    f = Field('site','edition',3,{'cash':0},acts)
    basis = Basis('target','date','count','alignment',('cohort',2))
    axes = tuple(N(name=k,states=('0','1'),ref='r'+k,reading='m'+k) for k in ('A','B'))
    bounds = tuple(Bound(basis,k,match(**{k:'1'}),F(1,2),F(1,2)) for k in ('A','B'))
    snapshot = N(basis=basis,axes=axes,bounds=bounds)
    study = N(_roles=lambda a:None,refs={'A':'rA','B':'rB'},meanings={'A':'mA','B':'mB'})
    links = tuple(Participation(k,r,match(**{a:'1'}),'controlled correspondence') for k,r,a in
                  (('work','worker','A'),('care','worker','B'),('second','other','B')))
    model = Correspondence(basis,f.scope,tuple((a.name,a.ref,a.reading) for a in axes),links,'controlled correspondence')
    claims = (Claim('care','worker',(('work','care'),),'controlled need'),
              Claim('second','other',(('work','second'),),'controlled need'))
    withdrawals = ((),('firm',)); offers=(('A',),('B',),('A','B'))
    s = Search(courses,snapshot,(),1,offers,withdrawals,'controlled search')
    situated = Situated(s,links,1,'controlled derivation')
    intent = bridge.ParticipationIntent(root,snapshot,claims,links,1,offers,withdrawals,'controlled intent',situated)
    prepared = bridge.Prepared(intent,())
    pos = PositionIntent(root,claims,withdrawals,'controlled position',courses)
    queries = (Query('care',('care',),1,(),'base'),Query('second',('second',),1,(),'base'),
               Query('withdraw',('care','second'),1,('firm',),'withdrawal'))
    c = Comparison(prepared,queries,'controlled comparison')
    req = conditional.Request(Distribution(c,pos,'controlled distribution'),'controlled inquiry')
    admitted = (courses,prepared,pos,*queries,c,req.base,req,model)
    origins = ('controlled historical origin',)
    def prepare(study_, intent_, admitted_, limits):
        assert study_ is study and intent_==intent and not limits
        return prepared,((N(field=f,origins=origins),model),)
    def root_fields(root_, admitted_, limits):
        assert root_==root and not limits
        return ((f,None,None,origins),),{'firm'}
    def verify(courses_,root_,claims_,**kw):
        assert courses_==courses and root_==root and claims_==claims
    monkeypatch.setattr(bridge,'_prepare',prepare)
    monkeypatch.setattr(material,'_root_fields',root_fields)
    monkeypatch.setattr(material,'verify',verify)
    monkeypatch.setattr(material,'dependencies',lambda p:(p,))
    return study,req,admitted,f


def test_actual_joint_distribution_and_conditional_staffing(fixture):
    study,req,ad,f=fixture
    out=conditional.read(study,req,admitted=ad)
    assert out.state=='COMPLETE_BOUNDED_CONDITIONAL_COHORT'
    assert out.packages==((('A','B'),),) and len(out.laws)==2
    assert out.material.visited==5 and out.checks==10
    base,withdrawn=out.material.cases
    assert base.capacity==(0,1) and withdrawn.capacity==(0,0)
    assert {s for o in base.outcomes for s in o.schedules}=={(),('work',),('care','work'),('second','work')}
    assert tuple(s for o in withdrawn.outcomes for s in o.schedules)==((),)
    for i,law in enumerate(out.laws):
        correlated=dict(law.focus_counts)[('1','1')]==1
        expected='care' if correlated else 'second'
        assert conditional.query_bounds(out,i)==((f.scope,'care',False,correlated),
            (f.scope,'second',False,not correlated),(f.scope,'withdraw',False,False))
        grants=((f.scope,expected,True),)
        assert conditional.query_bounds(out,i,grants)[0 if correlated else 1][2:]==(True,True)
        assert conditional.query_bounds(out,i,((f.scope,expected,False),))[0 if correlated else 1][2:]==(False,False)
    assert f.unknown=={'care','second'} and out.selected is None and out.probability is None


def test_actual_composed_reader_budget_refusals(fixture):
    study,req,ad,f=fixture
    for opts,state in (({'schedule_budget':1},'UNSEARCHED_MATERIAL'),
                       ({'table_budget':1},'UNSEARCHED_CONDITIONAL_OWNER_HOLD'),
                       ({'check_budget':1},'UNSEARCHED_STAFFING_BUDGET'),
                       ({'case_budget':1},'UNSEARCHED_OUTCOME_BUDGET')):
        out=conditional.read(study,req,admitted=ad,**opts)
        assert out.state==state and not out.laws and out.packages is None
