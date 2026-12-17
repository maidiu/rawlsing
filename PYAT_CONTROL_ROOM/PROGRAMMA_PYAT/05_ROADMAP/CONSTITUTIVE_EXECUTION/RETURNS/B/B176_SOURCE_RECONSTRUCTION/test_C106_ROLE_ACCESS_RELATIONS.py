from dataclasses import dataclass
from itertools import product
from random import Random
import pytest
from C106_ROLE_ACCESS_RELATIONS import AccessHold,_project
from C105_CORRELATED_ACCESS import _join,_signature
from C67_MATERIAL_DISCOVERY import digest


def test_role_relation_provenance_digest_covers_root_and_optional_batch():
    @dataclass(frozen=True)
    class Item:
        value: int
    assert digest((Item(1),None))==digest((Item(1),None))
    assert digest((Item(1),None))!=digest((Item(1),Item(2)))
    assert digest((Item(1),None))!=digest((Item(2),None))
    assert digest((Item(1),Item(2)))!=digest((Item(2),Item(1)))


def test_shared_role_receipt_projects_correlated_activity_grants_across_cases():
    work=('labor',6,'worker','other');care=('assist',7,'worker','other');elder=('assist',7,'beneficiary','elder')
    before={work:None,care:None,elder:True}
    req={(scope,k):cells for scope in ('law-1','law-2') for k,cells in (('work',(work,)),('care-1',(care,elder)),('care-2',(care,)))}
    groups,visited=_project(req,before,before,4)
    assert visited==4 and len(groups)==2
    assert all(rows==(tuple(False for _ in grants),tuple(True for _ in grants)) for grants,rows in groups)
    after={**before,care:False};groups,visited=_project(req,before,after,3)
    assert visited==3
    rel=tuple(((),grants,tuple(((),row) for row in rows)) for grants,rows in groups)
    cubes=_join((0,),rel,{},({},),100)
    assert len(cubes)==2 and all(not dict(c)[(s,k)] for _,c in cubes for s in ('law-1','law-2') for k in ('care-1','care-2'))
    assert _join((0,),rel,{('law-1','care-1'):True},({},),100)==()
    assert _project(req,before,before,3)[0] is None
    with pytest.raises(AccessHold):_project(req,before,{**before,elder:False},100)


def test_conjunctive_denial_does_not_identify_denied_role():
    a,b,c='worker','child','elder';before=dict.fromkeys((a,b,c))
    req={('scope','child'):(a,b),('scope','elder'):(a,c)}
    groups,_=_project(req,before,before,8)
    rel=tuple(((),g,tuple(((),row) for row in rows)) for g,rows in groups)
    cubes=_join((0,),rel,{('scope','child'):False},({},),100)
    assert {dict(x)[('scope','elder')] for _,x in cubes}=={False,True}
    groups,_=_project(req,before,{**before,a:False},4)
    assert groups[0][1]==((False,False),)
    with pytest.raises(AccessHold):_project(req,{**before,a:False},{**before,a:False},100)


def test_factored_role_projection_matches_independent_full_cell_oracle():
    rng=Random(106)
    for trial in range(120):
        cells=tuple(range(6));before=dict.fromkeys(cells)
        req={('scope',str(i)):tuple(k for k in cells if rng.randrange(3)==0) or (i,) for i in range(5)}
        after={k:rng.choice((None,None,True,False)) for k in cells}
        free=tuple(k for k in cells if after[k] is None)
        expected=set()
        for bits in product((False,True),repeat=len(free)):
            v={**after,**dict(zip(free,bits))}
            expected.add(tuple(all(v[k] for k in req[g]) for g in sorted(req)))
        groups,_=_project(req,before,after,4096)
        rel=tuple(((),g,tuple(((),row) for row in rows)) for g,rows in groups)
        cubes=_join((0,),rel,{},({},),4096)
        actual={tuple(dict(c)[g] for g in sorted(req)) for _,c in cubes}
        assert expected==actual


def test_composed_c95_revision_rebuilds_actual_situated_root():
    from dataclasses import replace
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    from C35_TARGET_FAMILY import capture
    from mastra.families import match
    from C94_SITUATED_REPRODUCTION import prepare as courses,receive as pos_receive,dependencies as course_dependencies
    from C97_SITUATED_PARTICIPATION import Condition,Search,prepare as scientific,receive,dependencies
    from C75_PARTICIPATION_BRIDGE import prepare as bridge_prepare
    from C80_COMMON_COHORT_CONTRAST import Query,Comparison
    from C102_COHORT_DISTRIBUTION import Request as Distribution
    from C103_CONDITIONAL_COHORT import Request as Conditional
    from C104_JOINT_INQUIRY import Inquiry
    from C95_SITUATED_ACCESS_REVISION import Answer,Batch,prepared_dependencies,resolve
    from C93_SITUATED_OPPORTUNITIES import prepare as opportunities,dependencies as root_dependencies
    from C73_RELATIONAL_POSITIONS import fields
    from C106_ROLE_ACCESS_RELATIONS import prepare,read,reconstruct
    from test_C94_SITUATED_REPRODUCTION import fixture
    from test_C75_PARTICIPATION_BRIDGE import target
    study,_=target();s,ad=fixture();root=s.root;s=replace(s,needs=s.needs[2:3]);ad=(*ad,s)
    p=courses(s,admitted=ad);ad=(*ad,*course_dependencies(p));snap=capture(study);axes={a.name:a for a in snap.axes}
    conditions=tuple(Condition(k,'assist',role,7,7,(bearer,),match(**{axis:'1'}),((axis,axes[axis].ref,axes[axis].reading),),'independent condition')
                     for k,role,bearer,axis in (('elder','beneficiary','elder','B'),('other','worker','other','A')))
    s=Search(p,snap,conditions,1,(('A',),('B',),('A','B')),((),),'common frame');ad=(*ad,snap,*conditions,s)
    q=scientific(study,s,admitted=ad);ad=(*ad,*dependencies(q));i=receive(study,q,admitted=ad,warrant='source correspondence');ad=(*ad,i)
    b=bridge_prepare(study,i,admitted=ad);ad=(*ad,b,*(m for _,_,m in b.correspondence))
    pos=pos_receive(p,admitted=ad,withdrawals=((),),warrant='material inquiry');query=Query('elder',('elder-care',),1,(),'same cohort')
    comp=Comparison(b,(query,),'one cohort');base=Distribution(comp,pos,'joined support');conditional=Conditional(base,'fixed constitution');inquiry=Inquiry(conditional,(),'bounded relation inquiry')
    ad=(*ad,pos,query,comp,base,conditional,inquiry)
    answer=Answer('assist',7,'worker','other',False,'independent dated denial','same role cell');batch=Batch(root,(answer,),'exact access evidence');ad=(*ad,answer,batch)
    prepared=prepare(study,inquiry,admitted=ad,batch=batch);ad=(*ad,prepared,*prepared.relations)
    assert prepared.state=='COMPLETE_BOUNDED_ROLE_RELATIONS'
    out=read(study,prepared,admitted=ad);assert out.cubes
    rev=prepared.revision;ad=(*ad,*prepared_dependencies(rev));after=opportunities(rev.search,admitted=ad);ad=(*ad,*root_dependencies(after));r=resolve(rev,after,admitted=ad);ad=(*ad,r)
    new=reconstruct(study,prepared,after,admitted=ad,warrant='independently received new root');ad=(*ad,new)
    (old,h),=fields(root,admitted=ad);(final,h2),=fields(new,admitted=ad)
    assert h==h2 and old.field.rules.keys()==final.field.rules.keys()
    assert final.field.unknown<old.field.unknown
    for k in old.field.unknown-final.field.unknown:
        assert final.field.rules[k].admitted is False
        assert all(dict(c)[(old.field.scope,k)] is False for _,c in out.cubes)
    with pytest.raises((AccessHold,DiscoveryHold)):reconstruct(study,prepared,after,admitted=tuple(x for x in ad if x!=answer),warrant='revoked evidence')
