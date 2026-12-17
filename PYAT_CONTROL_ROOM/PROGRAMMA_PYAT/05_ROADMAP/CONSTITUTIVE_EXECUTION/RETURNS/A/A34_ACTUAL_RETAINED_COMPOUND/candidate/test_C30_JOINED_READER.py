from fractions import Fraction as F
from mastra.field import Field,Activity,Record
from mastra.families import Basis,Bound,match,Held
from mastra.participation import Correspondence,Participation,reach
from exposure import Exposure
from C26_INTERPENETRATION import Binding,Conjunction
from C30_JOINED_READER import assemble,read


class Study:
    """Generated finite count family, NOT actual retained I03/S04 Study."""
    basis=Basis('generated','period','raw','same members',('four',4))
    refs={'A':'a','B':'b'}
    meanings={'A':'reported availability','B':'reported standing'}
    def __init__(self, overlap=None): self.overlap=overlap
    def _roles(self,axes): assert axes and set(axes)<=self.refs.keys()
    def evidence(self):
        bs=tuple(Bound(self.basis,k,match(**{k:1}),F(1,2),F(1,2)) for k in 'AB')
        if self.overlap is not None:
            bs+= (Bound(self.basis,'observed joint',match(A=1,B=1),self.overlap,self.overlap),)
        return self.basis,dict.fromkeys('AB',(0,1)),bs


def fixture(overlap=None, recorded=False):
    s=Study(overlap)
    a=Field('work','one',3,{'hours':1,'income':0},(
        Activity('entry',0,('p',),'arrival'),
        Activity('shift',1,('p','firm'),'work shift',uses={'hours':1},yields={'income':1}),
        Activity('training',1,('p','firm'),'paid study',uses={'hours':1},yields={'income':1}),
        Activity('claim',2,('p','office'),'income recognized',requires={'income':1},veto=('firm',))))
    b=Field('care','one',3,{'time':1,'standing':0},(
        Activity('care',1,('person','house'),'care',uses={'time':1}),
        Activity('course',1,('person','school'),'recognized study',uses={'time':1},yields={'standing':1}),
        Activity('apply',2,('person','bureau'),'standing required',requires={'standing':1},veto=('school',))))
    x=Binding(a.scope,(('hours','hour'),('income','income')),
              (('entry','entry'),('shift','shift'),('training','study'),('claim','apply')),
              (('p','p'),('firm','provider'),('office','office')),(),'work map')
    y=Binding(b.scope,(('time','hour'),('standing','standing')),
              (('care','care'),('course','study'),('apply','apply')),
              (('person','p'),('house','house'),('school','provider'),('bureau','office')),(),'care map')
    p=Conjunction('joint','one',3,(x,y),'generated shared hour, study, and application')
    r=Record(a.scope,1,(('entry',True),)+((('training',True),) if recorded else ()), 'work record')
    q=Record(b.scope,1,(),'care record incomplete')
    ex=Exposure(a.scope,'study','p',(('training',),),'income exposure')
    ey=Exposure(b.scope,'study','person',(('course',),),'standing exposure')
    def model(f,act,role,k):
        return Correspondence(s.basis,f.scope,((k,s.refs[k],s.meanings[k]),),
            (Participation(act,role,match(**{k:1}),f'hypothesis {k}'),),'local model')
    m,n=model(a,'training','p','A'),model(b,'course','person','B')
    j=assemble(s,(a,b),p,((r,(ex,)),(q,(ey,))),(m,n),admitted=(p,x,y,r,q,ex,ey,m,n))
    return s,j,(j.history.record,*j.history.exposures,j.correspondence)


def evaluate(s,j,admitted,**kw):
    return read(s,j,{'application':(('apply',),)},minimum=1,admitted=admitted,
                offers=('AB',),interventions=((),('provider',)),**kw)


def test_one_joined_reader_four_histories_and_empirical_material_separation():
    s,j,admitted=fixture()
    r=evaluate(s,j,admitted)
    assert r.historical_support.conclusion=='ALL_COHORTS' and r.revisions is None
    assert len(r.alternatives)==4
    for row in r.alternatives:
        a='study' in row.prefix.occurred
        assert row.historical_support.conclusion==('DEPENDS_ON_COHORT' if a else 'ALL_COHORTS')
        assert set(row.exposures)==({'0:study','1:study'} if a else set())
        assert row.prospective[0][1].conclusion==('DEPENDS_ON_COHORT' if a else 'IMPOSSIBLE')
        assert row.prospective[1][1].conclusion=='IMPOSSIBLE'
        assert row.material==(((),(int(a),int(a))),(('provider',),(0,0)))
        if a:
            assert row.prospective[0][1].possible[2]=={'p':(1,1)}
            assert row.prospective[0][1].packages==((('A','B'),),)
    s.overlap=F(1,2)
    a=evaluate(s,j,admitted)
    assert [x.prefix for x in r.alternatives]==[x.prefix for x in a.alternatives]
    assert [x.prospective[0][1].conclusion for x in a.alternatives].count('ALL_COHORTS')==1


def test_recorded_practice_refutes_joint_hypothesis_not_history():
    s,j,admitted=fixture(F(0),recorded=True)
    r=evaluate(s,j,admitted)
    assert len(r.alternatives)==1 and r.historical_support.conclusion=='IMPOSSIBLE'
    assert r.alternatives[0].prefix.occurred=={'entry','study'}
    assert len(r.revisions['conflicts'])==1 and len(r.revisions['conflicts'][0])==2
    assert len(r.revisions['revisions'])==2 and all(len(x[0])==1 for x in r.revisions['revisions'])
    assert len(r.revisions['observational_packages'])==2
    assert {x[0][1][0][3] for x in r.revisions['observational_packages']}=={'hypothesis A','hypothesis B'}
    assert all(x[1].conclusion=='IMPOSSIBLE' for x in r.alternatives[0].prospective)
    assert r.alternatives[0].historical_grade=='INHERITED_ROOT_IMPOSSIBILITY'
    assert r.alternatives[0].material[0][1]==(1,1)


def test_no_self_admission_or_truncated_history():
    import pytest
    s,j,admitted=fixture()
    with pytest.raises(Held,match='unadmitted'):
        evaluate(s,j,admitted[:-1])
    with pytest.raises(Held,match='incomplete history'):
        evaluate(s,j,admitted,history_budget=1)
    with pytest.raises(Held,match='prospective demand'):
        read(s,j,{'past':(('study',),)},minimum=1,admitted=admitted)
