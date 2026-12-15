from dataclasses import replace
from fractions import Fraction as F
from mastra.field import Field,Activity,Record
from mastra.horizon import Notice
from mastra.families import match,Held
from mastra.participation import Correspondence,Participation
from C26_INTERPENETRATION import Binding,Conjunction
from C30_JOINED_READER import assemble
from C31_HORIZON_PARTICIPATION import Premise,describe,secure
from test_C30_JOINED_READER import Study


def fixture(*,news=1,overlap=None,distinct=False,study=None,regime_switch=True):
    s=Study(overlap) if study is None else study
    arms=[]
    for i in range(2):
        second='q' if distinct else 'p'
        a=Field('work',str(i),3,{'hours':1},(
            Activity('entry',0,('p',),'arrival'),
            Activity('a',2,('p','firm'),'work permit',uses={'hours':1},admitted=(i==0 or not regime_switch),veto=('firm',))))
        b=Field('care',str(i),3,{'time':1},(
            Activity('b',2,(second,'bureau'),'care permit',uses={'time':1},admitted=(i==1 or not regime_switch),veto=('bureau',)),))
        x=Binding(a.scope,(('hours','hour'),),(('entry','entry'),('a','a')),
                  (('p','p'),('firm','firm')),(),'work identity')
        y=Binding(b.scope,(('time','hour'),),(('b','b'),),
                  ((second,second),('bureau','bureau')),(),'care identity')
        c=Conjunction('joint',str(i),3,(x,y),'same dated resource and bearer identities')
        r=Record(a.scope,0,(('entry',True),),'independent baseline')
        def model(f,act,role,k):
            return Correspondence(s.evidence()[0],f.scope,((k,s.refs[k],s.meanings[k]),),
                (Participation(act,role,match(**{k:1}),'baseline profile '+k),),'common modeled frame')
        m,n=model(a,'a','p','A'),model(b,'b',second,'B')
        arms.append(assemble(s,(a,b),c,((r,()),(None,())),(m,n),admitted=(c,x,y,r,m,n)))
    notices=() if news is None else (Notice(news,'office','independent public notice',('A','B')),)
    p=Premise(tuple(map(describe,arms)),s.evidence()[0],(('entry','office'),('a','office'),('b','office')),
              notices,0,'matched prospective acts and jurisdiction','same named pre-intervention bearers',
              'hypothetical fixed baseline reports across matched interventions')
    admitted=(p,*notices,*(a.history.record for a in arms),*(a.correspondence for a in arms))
    return s,arms,p,admitted


def evaluate(s,arms,p,admitted,**kw):
    return secure(s,arms,p,{'service':(('a',),('b',))},minimum=1,admitted=admitted,
                  offers=('A','B','AB'),**kw)


def test_material_hindsight_is_not_policy_and_policy_not_empirical_staffing():
    for news in (None,3):
        s,a,p,g=fixture(news=news)
        r=evaluate(s,a,p,g)
        assert r.material.retrospective==(1,1) and r.material.guaranteed_same==0
        assert r.conclusion=='IMPOSSIBLE'
    s,a,p,g=fixture()
    r=evaluate(s,a,p,g)
    assert r.material.guaranteed_same==1 and r.conclusion=='DEPENDS_ON_COHORT'
    assert r.possible.assignment=={'p':(1,1)}
    assert r.packages==((('A','B'),),)
    assert r.possible.secure_roles==('service',)
    instructions={x.key:x for x in r.possible.instructions}
    assert instructions['a'].decide({0:'A'}) and not instructions['a'].decide({0:'B'})
    assert instructions['b'].decide({0:'B'}) and not instructions['b'].decide({0:'A'})
    s.overlap=F(1,2)
    yes=evaluate(s,a,p,g)
    assert yes.conclusion=='ALL_COHORTS' and yes.history==r.history
    s.overlap=F(0)
    no=evaluate(s,a,p,g)
    assert no.conclusion=='IMPOSSIBLE' and no.material.guaranteed_same==1 and no.history==r.history
    s.overlap=F(1,2)
    blocked=evaluate(s,a,p,g,withdrawn=('firm',))
    assert blocked.conclusion=='IMPOSSIBLE' and blocked.material.guaranteed_same==0


def test_distinct_bearers_not_forced_to_share_profile_and_no_self_admission():
    import pytest
    s,a,p,g=fixture(overlap=F(0),distinct=True)
    r=evaluate(s,a,p,g)
    assert r.conclusion=='ALL_COHORTS' and r.possible.assignment=={'p':(1,0),'q':(0,1)}
    with pytest.raises(Held,match='unadmitted common'):
        evaluate(s,a,p,g[1:])
    with pytest.raises(Held,match='unadmitted office notice'):
        evaluate(s,a,p,(g[0],*g[2:]))
    with pytest.raises(Held,match='history expansion'):
        evaluate(s,a,p,g,history_budget=1)
