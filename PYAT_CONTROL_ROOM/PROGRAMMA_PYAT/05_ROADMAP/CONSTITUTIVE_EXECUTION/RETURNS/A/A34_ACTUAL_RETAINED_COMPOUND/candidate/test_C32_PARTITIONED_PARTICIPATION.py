from dataclasses import replace
from fractions import Fraction as F
from mastra.field import Field,Activity
from mastra.families import Basis,Bound,match,Held
from mastra.participation import Correspondence,Participation
from test_C30_JOINED_READER import Study
from C32_PARTITIONED_PARTICIPATION import Pool,Partition,reach
import pytest


def fixture(hours=2,overlap=None,other=F(1)):
    a=Study(overlap); a.basis=Basis('workers','period','raw','qualified workers',('workers',4))
    class Care(Study):
        basis=Basis('carers','period','raw','qualified carers',('carers',2))
        def evidence(self):
            return self.basis,{'A':(0,1)},(Bound(self.basis,'carer margin',match(A=1),other,other),)
    b=Care()
    field=Field('shared','one',2,{'hour':hours},(
        Activity('work',1,('w','firm'),'work',uses={'hour':1},veto=('firm',)),
        Activity('care',1,('c','house'),'care',uses={'hour':1},veto=('house',))))
    m=Correspondence(a.basis,field.scope,tuple((k,a.refs[k],a.meanings[k]) for k in 'AB'),
        (Participation('work','w',match(A=1,B=1),'joint requirement'),),'worker projection')
    n=Correspondence(b.basis,field.scope,(('A',b.refs['A'],b.meanings['A']),),
        (Participation('care','c',match(A=1),'care requirement'),),'carer projection')
    p=Partition(field.scope,(Pool('w',m),Pool('c',n)),'distinct hypothetical staffing memberships','unlinked local law family')
    return {'w':a,'c':b},field,p,(p,m,n)


def evaluate(s,f,p,ad,**kw):
    return reach(s,f,p,{'worker':(('work',),),'carer':(('care',),)},minimum=2,
                 admitted=ad,offers=(('w','AB'),('c','A')),**kw)


def test_independent_frames_shared_resource_and_local_discriminant():
    s,f,p,ad=fixture()
    r=evaluate(s,f,p,ad)
    assert r.conclusion=='DEPENDS_ON_COHORT' and r.material_capacity==(2,2)
    assert r.packages==((('w',('A','B')),),)
    assert r.possible[2]=={'w':('w',(1,1)),'c':('c',(1,))}
    assert {k[0] for k in r.possible[0]}=={'w','c'}
    assert ('c','carer margin') in r.sources
    s,f,p,ad=fixture(overlap=F(1,2))
    assert evaluate(s,f,p,ad).conclusion=='ALL_COHORTS'
    assert evaluate(s,f,p,ad,withdrawn=('firm',)).material_capacity==(1,1)
    s,f,p,ad=fixture(overlap=F(0))
    assert evaluate(s,f,p,ad).conclusion=='IMPOSSIBLE'
    s,f,p,ad=fixture(hours=1,overlap=F(1,2))
    r=evaluate(s,f,p,ad)
    assert r.conclusion=='IMPOSSIBLE' and r.material_capacity==(1,1)
    s,f,p,ad=fixture(overlap=F(1,2),other=F(0))
    r=evaluate(s,f,p,ad)
    assert r.conclusion=='IMPOSSIBLE' and r.material_capacity==(2,2)


def test_admission_same_membership_and_bearer_cross_pool_rejected():
    s,f,p,ad=fixture()
    with pytest.raises(Held,match='unadmitted'):
        evaluate(s,f,p,ad[1:])
    s['c'].basis=replace(s['c'].basis,frame=s['w'].basis.frame)
    n=replace(p.pools[1].correspondence,basis=s['c'].basis)
    p=replace(p,pools=(p.pools[0],Pool('c',n)))
    with pytest.raises(Held,match='same membership'):
        evaluate(s,f,p,(p,p.pools[0].correspondence,n))
    s,f,p,ad=fixture()
    n=replace(p.pools[1].correspondence,links=(Participation('care','w',match(A=1),'unlinked same bearer'),))
    p=replace(p,pools=(p.pools[0],Pool('c',n)))
    with pytest.raises(Held,match='one bearer'):
        evaluate(s,f,p,(p,p.pools[0].correspondence,n))


def test_actual_conditioned_prefix_uses_its_own_model_scope():
    from mastra.field import Record
    s,f,p,ad=fixture(overlap=F(1,2))
    r=Record(f.scope,1,(('work',True),),'independently observed work')
    worlds=f.prefixes(r,admitted=(r,),budget=8)
    assert len(worlds)==2
    for world in worlds:
        pools=tuple(Pool(a.name,replace(a.correspondence,scope=world.scope)) for a in p.pools)
        premise=replace(p,scope=world.scope,pools=pools)
        result=evaluate(s,world,premise,(premise,*(a.correspondence for a in pools)))
        assert result.conclusion==('ALL_COHORTS' if 'care' in world.prefix.occurred else 'IMPOSSIBLE')
