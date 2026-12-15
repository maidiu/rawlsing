from fractions import Fraction as F
from types import SimpleNamespace as N
from mastra.families import Basis, Bound, match
from mastra.field import Activity, Field, Record
from mastra.participation import Participation, Correspondence, reach
from historical_transfer import condition_history


class Study:
    """Explicit generated finite count constraints, not I03 or retained Study."""
    calls=0
    refs={'A':'generated A'}
    meanings={'A':'generated capability'}
    basis=Basis('generated','period','count','fixture',('four',4))
    def _roles(self,axes): assert tuple(axes)==('A',)
    def evidence(self):
        return self.basis,{'A':(0,1)},(Bound(self.basis,'interval',match(A=1),F(1,2),F(3,4)),)


def test_actual_reach_and_historical_discriminants():
    s=Study()
    # Two mandatory, a third possible, a fourth possible, all need distinct
    # capable bearers. Admissible count of capable people is 2 or 3.
    f=Field('test','edition',1,{},tuple(Activity(k,0,(k,),'generated') for k in 'abcd'))
    record=Record(f.scope,0,(('a',True),('b',True)),'independent generated attendance')
    model=Correspondence(s.basis,f.scope,(('A',s.refs['A'],s.meanings['A']),),
        tuple(Participation(k,k,match(A=1),'explicit modeled link') for k in 'abcd'),'fixture premise')
    parent=reach(s,f,model,{},minimum=0,record=record,admitted=(record,))
    assert parent.conclusion=='ALL_COHORTS'
    rival=N(predictors=('A',),narrow=model,broad=model,unseen=N(cells=frozenset()))
    root=N(rounds=(N(discovery=N(record=record,rivals=(rival,)),tests=((parent,parent),)),))
    result=condition_history(s,f,record,root,admitted=(record,),root_snapshot=(s.evidence(),s.calls))
    observed={len(h.prefix.occurred):h.endpoints[0][0].conclusion for h in result.histories}
    assert observed=={2:'ALL_COHORTS',3:'DEPENDS_ON_COHORT',4:'IMPOSSIBLE'}
    assert len(result.histories)==4 and result.executed_reach==4
    assert result.next_operation=='OFFER_INDEPENDENT_DATED_MATERIAL_OBSERVATION'
    for d in result.discriminants:
        assert d.observation_sets==(frozenset({'c','d'}),)
    print('actual reach:',observed,'histories',len(result.histories),'observations',[(x.distinction,x.observation_sets) for x in result.discriminants])
