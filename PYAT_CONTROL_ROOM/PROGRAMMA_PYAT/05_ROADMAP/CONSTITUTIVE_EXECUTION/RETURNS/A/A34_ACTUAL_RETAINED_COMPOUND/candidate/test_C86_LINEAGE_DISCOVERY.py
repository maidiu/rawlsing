from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C72_HISTORICAL_FORMATION import _vocabulary
from C86_LINEAGE_DISCOVERY import (Menu,Member,GroupFact,BoundaryFact,Adjacent,Search,prepare,receive,
    candidate_dependencies,identity,refine,KINDS)
from test_C85_EVOLVING_IDENTITIES import renamed


def inputs(max_changes=0,birth=False,split=False):
    h,ad=renamed(birth);c=h.continuities[0];a,b=h.epochs;ov,nv=_vocabulary(a),_vocabulary(b);menus=[]
    for k in KINDS:
        original=getattr(c,k);links=tuple((x,y) for g in original for x in g.before for y in g.after)
        if k=='practices':links=tuple((x,y) for x in sorted(ov[k]) for y in sorted(nv[k]))
        menus.append(Menu(k,links,tuple(sorted(ov[k])) if k=='practices' and split else (),
                          tuple(sorted(nv[k])) if k=='practices' and split else tuple(y for g in original if not g.before for y in g.after),
                          2 if k=='practices' and split else 1,2 if k=='practices' and split else 1,False,
                          'explicit finite relation candidates, not observed identities'))
    e=Adjacent(1,2,tuple(menus),(),(),'independent candidate scope')
    s=Search(h.site,h.epochs,(e,),max_changes,h.correspondence,h.product_warrant,'bounded lineage comparison')
    return s,(*ad,*menus,e,s)


def admitted_family(s,ad):
    p=prepare(s,admitted=ad);return p,(*ad,p,*candidate_dependencies(p))


def test_material_history_discriminates_renamed_practices():
    s,ad=inputs();p,ad=admitted_family(s,ad)
    assert p.state=='COMPLETE_BOUNDED_LINEAGE_MENU' and len(p.candidates)==2
    with pytest.raises(DiscoveryHold):receive(p,admitted=tuple(x for x in ad if x!=p.candidates[0]))
    f=receive(p,admitted=ad);assert f.state=='COMPATIBLE_LINEAGE_HISTORIES'
    viable=[r for r in f.formations if r.state=='COMPATIBLE_BOUNDED_FORMATIONS'];assert len(viable)==1
    assert viable[0].minimum_changes==0 and viable[0].path_count==1
    assert [(g.before,g.after) for g in viable[0].intent.continuities[0].practices]==[(('care',),('assist',)),(('work',),('labor',))]
    assert any(r.state=='NO_HISTORY_WITHIN_CHANGE_BOUND' for r in f.formations)
    # A one-change model retains the alternative, never ranks it as false.
    t=replace(s,max_changes=1);p2,ad2=admitted_family(t,(*ad,t));f2=receive(p2,admitted=ad2)
    assert len([r for r in f2.formations if r.state=='COMPATIBLE_BOUNDED_FORMATIONS'])==2
    assert {r.minimum_changes for r in f2.formations}=={0,1}
    assert receive(p2,admitted=ad2,history_limits={'state_budget':1}).state=='UNSEARCHED_FORMATIONS'


def test_split_birth_retirement_and_independent_group_facts():
    s,ad=inputs(1,True,True);p,ad=admitted_family(s,ad)
    assert len(p.candidates)>2
    e=s.adjacent[0];g=GroupFact('independent-split','practices',Member('before','care'),Member('after','support'),True,'dated document','co-lineage witnessed')
    h=GroupFact('separate','practices',Member('before','care'),Member('before','work'),False,'dated document','distinct predecessor groups')
    b=BoundaryFact('no-retirement','practices',Member('before','work'),True,'dated document','predecessor continued')
    e2=replace(e,groups=(g,h),boundaries=(b,));s2=replace(s,adjacent=(e2,));ad2=(*ad,g,h,b,e2,s2)
    r=refine(p,(e2,),admitted=ad2)
    assert 0<len(r.candidates)<len(p.candidates)
    assert {identity(x) for x in r.candidates}<{identity(x) for x in p.candidates}
    for x in r.candidates:
        groups=x.continuities[0].practices
        assert any('care' in v.before and 'support' in v.after for v in groups)
        assert any('work' in v.before and v.after for v in groups)
    ad2=(*ad2,r,*candidate_dependencies(r));f=receive(r,admitted=ad2)
    assert all(v.state=='COMPATIBLE_BOUNDED_FORMATIONS' and v.minimum_changes==1 for v in f.formations)
    assert any(any(c[0]=='practices' and len(c[2])>1 for c in v.identity_changes[0].changes) for v in f.formations)
    contradiction=replace(g,key='counter',together=False);e3=replace(e2,groups=(*e2.groups,contradiction));s3=replace(s2,adjacent=(e3,))
    q=refine(r,(e3,),admitted=(*ad2,contradiction,e3,s3));assert q.state=='NO_BOUNDED_LINEAGE'
    assert prepare(s,admitted=ad,group_budget=1).state=='UNSEARCHED_LINEAGE'
    assert prepare(s,admitted=ad,node_budget=1).state=='UNSEARCHED_LINEAGE'
    with pytest.raises(DiscoveryHold):prepare(s2,admitted=tuple(x for x in ad2 if x!=g))
    with pytest.raises(DiscoveryHold):refine(r,(e,),admitted=ad2)


def test_exact_cover_matches_independent_set_partition_oracle():
    s,ad=inputs(1,True,True);p=prepare(s,admitted=ad)
    items=(('before','care'),('before','work'),('after','assist'),('after','labor'),('after','support'))
    def partitions(xs):
        if not xs:
            yield ()
            return
        for tail in partitions(xs[1:]):
            yield ((xs[0],),*tail)
            for i,g in enumerate(tail):
                yield (*tail[:i],(xs[0],*g),*tail[i+1:])
    def groups(row):
        return tuple(sorted((tuple(sorted(v for side,v in g if side=='before')),
                             tuple(sorted(v for side,v in g if side=='after'))) for g in row))
    oracle={groups(row) for row in partitions(items) if all(len(a)<=2 and len(b)<=2 and
            ((a and b) or len(a)+len(b)==1) for a,b in groups(row))}
    actual={tuple((g.before,g.after) for g in h.continuities[0].practices) for h in p.candidates}
    assert len(p.candidates)==len(actual)==len(oracle)==31 and actual==oracle
