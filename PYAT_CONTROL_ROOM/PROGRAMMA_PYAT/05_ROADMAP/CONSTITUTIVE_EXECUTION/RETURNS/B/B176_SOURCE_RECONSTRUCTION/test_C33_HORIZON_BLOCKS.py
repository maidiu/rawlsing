from dataclasses import replace
from fractions import Fraction as F
from mastra.families import Basis,match,Held
from mastra.participation import Correspondence,Participation
from test_C31_HORIZON_PARTICIPATION import fixture as common_fixture
from test_C30_JOINED_READER import Study
from C33_HORIZON_BLOCKS import Regime,PoolFamily,Premise,secure
import pytest


def fixture(news=1,overlap=None,distinct=True):
    _,arms,common,_=common_fixture(news=news,distinct=distinct)
    workers=Study(overlap); workers.basis=Basis('workers','period','raw','workers',('workers',4))
    carers=Study(F(0)); carers.basis=Basis('carers','period','raw','carers',('carers',4))
    roots=tuple(j.field for j in arms)
    def model(f,study,act,bearer,event,axes):
        return Correspondence(study.basis,f.scope,tuple((k,study.refs[k],study.meanings[k]) for k in axes),
            (Participation(act,bearer,event,'local condition'),),'local projection')
    wm=tuple(model(f,workers,'a','p',match(A=1,B=1),'AB') for f in roots)
    cm=tuple(model(f,carers,'b','q' if distinct else 'p',match(B=1),'B') for f in roots)
    p=Premise(tuple(Regime(j.field.scope,j.history.record,j.history.exposures) for j in arms),
              (PoolFamily('work',wm),PoolFamily('care',cm)),common.offices,common.notices,0,
              common.correspondence,common.same_bearers,common.preintervention_profile,
              'disjoint hypothetical pools','product possible-law family')
    admitted=(p,*p.notices,*wm,*cm,*(j.history.record for j in arms))
    return {'work':workers,'care':carers},roots,p,admitted


def evaluate(s,f,p,ad,**kw):
    return secure(s,f,p,{'service':(('a',),('b',))},minimum=1,admitted=ad,
                  offers=(('work','AB'),('care','B')),**kw)


def test_two_distinct_source_blocks_share_one_nonanticipating_policy():
    s,f,p,ad=fixture()
    r=evaluate(s,f,p,ad)
    assert r.material.retrospective==(1,1) and r.material.guaranteed_same==1
    assert r.empirical.conclusion=='DEPENDS_ON_COHORT'
    assert r.empirical.packages==((('work',('A','B')),),)
    w=r.empirical.possible
    assert w.assignment=={'p':('work',(1,1)),'q':('care',(1,))}
    instructions={x.key:x for x in w.instructions}
    assert instructions['a'].decide({0:'A'}) and instructions['b'].decide({0:'B'})
    s['work'].overlap=F(1,2)
    assert evaluate(s,f,p,ad).empirical.conclusion=='ALL_COHORTS'
    s['work'].overlap=F(0)
    no=evaluate(s,f,p,ad)
    assert no.empirical.conclusion=='IMPOSSIBLE' and no.material.guaranteed_same==1
    s,f,p,ad=fixture(news=3,overlap=F(1,2))
    no=evaluate(s,f,p,ad)
    assert no.empirical.conclusion=='IMPOSSIBLE' and no.material.guaranteed_same==0


def test_cross_regime_partition_and_admission_refusal():
    s,f,p,ad=fixture(distinct=False)
    with pytest.raises(Held,match='one bearer'):
        evaluate(s,f,p,ad)
    s,f,p,ad=fixture()
    with pytest.raises(Held,match='unadmitted'):
        evaluate(s,f,p,ad[1:])
    with pytest.raises(Held,match='history expansion'):
        evaluate(s,f,p,ad,history_budget=1)
