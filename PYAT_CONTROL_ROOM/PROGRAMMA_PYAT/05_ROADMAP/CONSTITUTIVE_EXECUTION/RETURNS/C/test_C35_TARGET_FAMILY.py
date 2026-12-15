from dataclasses import replace
from fractions import Fraction as F
import pytest
from mastra.families import Basis,Bound,match,Held,Inconsistent
from mastra.field import Field,Activity
from mastra.participation import Correspondence,Participation,reach
from C35_TARGET_FAMILY import Axis,Map,Clock,Source,Premise,TargetFamily,capture


class Local:
    refs={'x':'local x'}
    meanings={'x':'source reading'}
    def __init__(self,name,positive=F(1)):
        self.basis=Basis(name,'period','raw','local scope',(name,2));self.positive=positive
    def _roles(self,axes): assert axes==('x',)
    def evidence(self):
        return self.basis,{'x':(0,1)},(Bound(self.basis,'measured',match(x=1),self.positive,self.positive),)


def fixture(overlap=None,*,target_n=4):
    studies={k:Local(k) for k in ('L','R')}
    b=Basis('hypothetical target','period','modeled counts','explicit scope',('target',target_n))
    axes=tuple(Axis(k,k,'qualified '+k,(0,1)) for k in ('A','B','left','right'))
    sources=tuple(Source(k,capture(studies[k]),m,(Map('x',a,((0,0),(1,1)),'qualified recoding'),),'subset premise')
                  for k,m,a in [('L','left','A'),('R','right','B')])
    bounds=() if overlap is None else (Bound(b,'independent overlap',match(left=1,right=1),overlap,overlap),)
    p=Premise(b,axes,sources,bounds,'explicit target law, no identified respondents')
    return studies,p


def evaluate(s,p,*,members=False,withdrawn=()):
    family=TargetFamily(s,p,admitted=(p,))
    f=Field('joint','one',1,{},(Activity('work',1,('p',),'work',veto=('office',)),))
    event=match(A=1,B=1,**({'left':1,'right':1} if members else {}))
    m=Correspondence(p.basis,f.scope,tuple((a,family.refs[a],family.meanings[a]) for a in event.axes),
                     (Participation('work','p',event,'hypothetical condition'),),'explicit participation')
    return reach(family,f,m,{'service':(('work',),)},minimum=1,offers=(('A','B'),('left','right')),withdrawn=withdrawn)


def test_overlap_and_uncovered_members_survive_actual_participation():
    s,p=fixture()
    r=evaluate(s,p)
    assert r.conclusion=='DEPENDS_ON_COHORT' and r.packages==((('A','B'),),)
    assert evaluate(s,p,members=True).conclusion=='DEPENDS_ON_COHORT'
    s,p=fixture(F(1,4))
    assert evaluate(s,p).conclusion=='ALL_COHORTS'
    assert evaluate(s,p,members=True).conclusion=='ALL_COHORTS'
    assert evaluate(s,p,withdrawn=('office',)).conclusion=='IMPOSSIBLE'
    s,p=fixture(F(0))
    assert evaluate(s,p).conclusion=='DEPENDS_ON_COHORT'
    assert evaluate(s,p,members=True).conclusion=='IMPOSSIBLE'
    s,p=fixture(target_n=3)
    assert evaluate(s,p).conclusion=='ALL_COHORTS'


def test_no_self_admission_changed_source_mapping_or_impossible_coverage():
    s,p=fixture()
    with pytest.raises(Held,match='unadmitted'): TargetFamily(s,p,admitted=())
    family=TargetFamily(s,p,admitted=(p,))
    s['L'].positive=F(0)
    with pytest.raises(Held,match='changed source'): family.evidence()
    s,p=fixture()
    wrong=replace(p.sources[0],maps=(Map('x','A',((0,1),(1,1)),'bad'),))
    q=replace(p,sources=(wrong,p.sources[1]))
    with pytest.raises(Held,match='bijective'): TargetFamily(s,q,admitted=(q,))
    s,p=fixture(F(3,4))
    with pytest.raises(Inconsistent): evaluate(s,p)


def test_source_release_clock_requires_explicit_mapping():
    s,p=fixture()
    s['L'].basis=replace(s['L'].basis,time='release-L')
    a=replace(p.sources[0],snapshot=capture(s['L']))
    q=replace(p,sources=(a,p.sources[1]))
    with pytest.raises(Held,match='clock correspondence'): TargetFamily(s,q,admitted=(q,))
    a=replace(a,clock=Clock('release-L','period','same independently qualified reference period'))
    q=replace(p,sources=(a,p.sources[1]))
    assert evaluate(s,q).conclusion=='DEPENDS_ON_COHORT'
    wrong=replace(a,clock=Clock('release-X','period','wrong release'))
    q=replace(p,sources=(wrong,p.sources[1]))
    with pytest.raises(Held,match='unbound measurement clock'): TargetFamily(s,q,admitted=(q,))
