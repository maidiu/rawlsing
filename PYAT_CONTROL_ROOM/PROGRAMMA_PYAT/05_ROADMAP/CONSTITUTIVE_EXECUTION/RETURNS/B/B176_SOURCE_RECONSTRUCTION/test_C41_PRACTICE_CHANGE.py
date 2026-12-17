from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import pytest
from mastra.families import Basis, Bound, match, Held, Inconsistent
from mastra.field import Field, Activity, Record
from mastra.participation import Correspondence, Participation
from C35_TARGET_FAMILY import capture
from C41_PRACTICE_CHANGE import Arm, AxisMap, Premise, Pattern, compare


class Study:
    refs={k:k for k in 'PAR'}
    meanings={k:'qualified '+k for k in 'PAR'}
    def __init__(self, name, observations):
        self.basis=Basis(name,name,'finite counts','hypothetical dated risk set',(name,4))
        self.observations=observations
    def _roles(self, axes):
        assert len(set(axes))==len(axes) and set(axes)<=set('PAR')
    def evidence(self):
        return self.basis,{k:(0,1) for k in 'PAR'},tuple(
            Bound(self.basis,'independent '+str(i),match(**e),F(n,4),F(n,4))
            for i,(e,n) in enumerate(self.observations))


def joint(counts):
    return tuple((dict(zip('PAR',c)),counts.get(c,0)) for c in product((0,1),repeat=3))


def fixture(left,right):
    studies=tuple(Study(k,v) for k,v in [('before',left),('after',right)])
    fields=[]; arms=[]
    for i,s in enumerate(studies):
        f=Field('site',str(i),2,{'stock':2},(
            Activity('work',1,('p',),'independent work record',uses={'stock':1}),
            Activity('other',1,('q',),'independent alternative record',uses={'stock':1}),
            Activity('meeting',1,('p','q'),'unrecorded meeting')))
        rec=Record(f.scope,1,(('work',True),('other',True)),'partial independent record')
        m=Correspondence(s.basis,f.scope,(('A',s.refs['A'],s.meanings['A']),),(
            Participation('work','p',match(A=1),'explicit modeled practice correspondence'),
            Participation('other','q',match(A=0),'explicit modeled alternative correspondence')),
            'hypothetical local assignment, no respondents')
        a=Arm(capture(s),rec,m,i,tuple(AxisMap(k,((0,0),(1,1)),'exact hypothetical code map')
                                     for k in 'PAR'),'independent local scope')
        fields.append(f); arms.append(a)
    p=Premise(tuple(arms),'explicit modeled cross-period comparison, no linked members')
    return studies,tuple(fields),p,(p,*(a.record for a in arms),*(a.model for a in arms))


def run(s,f,p,ad,**kw): return compare(s,f,p,admitted=ad,**kw)


def test_same_practice_and_position_different_reporting():
    s,f,p,ad=fixture(joint({(0,0,0):2,(0,1,1):2}),joint({(0,0,1):2,(0,1,1):2}))
    r=run(s,f,p,ad)
    assert tuple(w.pattern for w in r.alternatives)==(Pattern(False,False,False,True,False),)
    for counts,history,assignment in r.alternatives[0].arms:
        assert sum(counts.values())==4 and {'work','other'}<=history.occurred
        assert assignment['p'][0]==1 and assignment['q'][0]==0


def test_unmatched_position_is_not_equal_practice_or_reporting():
    s,f,p,ad=fixture(joint({(0,0,0):2,(0,1,1):2}),joint({(1,0,0):2,(1,1,1):2}))
    r=run(s,f,p,ad)
    assert tuple(w.pattern for w in r.alternatives)==(Pattern(True,False,True,False,True),)


def test_report_marginals_leave_rival_practice_and_reporting_changes():
    s,f,p,ad=fixture((({'P':0},4),({'R':1},1)),(({'P':0},4),({'R':1},3)))
    offers=((0,('P','A','R')),(1,('P','A','R')),(0,('R',)),(1,('R',)))
    r=run(s,f,p,ad,offers=offers)
    patterns={w.pattern for w in r.alternatives}
    assert Pattern(False,True,False,False,False) in patterns
    assert Pattern(False,False,False,True,False) in patterns
    assert Pattern(False,True,False,True,False) in patterns
    assert r.packages==((offers[0],offers[1]),)
    assert r.counterexamples and r.identification=='SUFFICIENT_OFFERS'
    insufficient=run(s,f,p,ad,offers=offers[2:])
    assert not insufficient.packages and insufficient.identification=='NO_SUFFICIENT_OFFER'
    for _,pair in r.counterexamples: assert pair[0].pattern!=pair[1].pattern
    with pytest.raises(Held,match='incomplete comparative pattern'):
        run(s,f,p,ad,pattern_budget=1)


def test_actual_material_participants_and_admission_are_not_rewritten():
    s,f,p,ad=fixture((( {'P':0},4),({'A':0},4)),(({'P':0},4),))
    with pytest.raises(Inconsistent,match='recorded premises'): run(s,f,p,ad)
    with pytest.raises(Held,match='unadmitted'): run(s,f,p,ad[1:])
    s,f,p,ad=fixture((( {'P':0},4),),(({'P':0},4),))
    s[0].observations=tuple(s[0].observations)+(({'R':1},2),)
    with pytest.raises(Held,match='changed comparative evidence'): run(s,f,p,ad)


def test_independent_practice_change_with_identical_report_marginals():
    observations=(({'P':0},4),({'R':1},4))
    s,_,old,_=fixture(observations,observations)
    fields=[]; arms=[]
    for i,(study,arm) in enumerate(zip(s,old.arms)):
        profiles=(1,0,0,0) if i==0 else (1,1,1,0)
        acts=tuple(Activity('act'+str(k),1,('person'+str(k),),'independent practice register')
                   for k in range(4))
        f=Field('site',str(i),2,{},acts)
        links=tuple(Participation(a.key,a.parties[0],match(A=v),'admitted practice classification')
                    for a,v in zip(acts,profiles))
        m=replace(arm.model,scope=f.scope,links=links)
        rec=Record(f.scope,1,tuple((a.key,True) for a in acts),'complete local practice register')
        fields.append(f); arms.append(replace(arm,model=m,record=rec))
    p=replace(old,arms=tuple(arms)); ad=(p,*(a.record for a in arms),*(a.model for a in arms))
    r=run(s,fields,p,ad)
    assert tuple(w.pattern for w in r.alternatives)==(Pattern(False,True,False,False,False),)
    assert r.identification=='ALREADY_IDENTIFIED'
    partial=tuple(replace(a,record=replace(a.record,decisions=(('act0',True),('act3',True))))
                  for a in arms)
    p=replace(p,arms=partial); ad=(p,*(a.record for a in partial),*(a.model for a in partial))
    r=run(s,fields,p,ad)
    assert Pattern(False,False,False,False,False) in {w.pattern for w in r.alternatives}
    assert Pattern(False,True,False,False,False) in {w.pattern for w in r.alternatives}
    assert r.identification=='OBSERVATIONS_NOT_REQUESTED'
