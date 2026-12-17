"""Exact bounded relation, with controlled independent owner rows."""
from dataclasses import replace
from itertools import product
import pytest
from B142_FORMATION_ASSOCIATIONS import Association, compile_relation
from mastra.families import Held

R=('R1','R2')
M=('F1','F2')
PAIRS=tuple(product(R,M))


def offer(r,f):
    return Association(r,f,r+' could explain '+f)


def grant(edge):
    return replace(edge,warrant='independent premise')


def read(proposed,accepted=(),admitted=(),**opts):
    return compile_relation(R,M,proposed,accepted,admitted=admitted,**opts)


def test_three_edges_and_one_unsearched_pair():
    p=(offer('R1','F1'),offer('R2','F1'),offer('R1','F2'))
    a=tuple(map(grant,p))
    rel=read(p,a,a)
    assert rel.rival_ids==R and rel.material_ids==M
    assert rel.edges==(a[0],a[2],a[1]) and rel.edges[0] is a[0]
    assert rel.unsearched==(('R2','F2'),) and rel.unadmitted==()
    # Group the admitted edges by the existing physical owner ID. One actual
    # material record remains one record, independently of account incidence.
    physics={'F1':object(),'F2':object()}
    accounts={m:tuple(e.rival_id for e in rel.edges if e.material_id==m) for m in M}
    assert accounts=={'F1':('R1','R2'),'F2':('R1',)} and len(physics)==2


def test_origin_no_admission_and_no_implicit_cartesian_product():
    p=(offer('R1','F1'),offer('R2','F1'),offer('R1','F2'))
    rel=read(p)
    assert rel.edges==() and rel.unsearched==(('R2','F2'),)
    assert rel.unadmitted==(('R1','F1'),('R1','F2'),('R2','F1'))
    assert read(()).unsearched==PAIRS


def test_revocation_and_exact_accepted_subset():
    p=(offer('R1','F1'),offer('R2','F1'),offer('R1','F2'));a=tuple(map(grant,p))
    rel=read(p,a,a[1:])
    assert rel.edges==(a[2],a[1]) and rel.unadmitted==(('R1','F1'),)
    assert rel==read(p,a[1:],a[1:])
    assert read(p,(),a).edges==()  # admitted alone does not explicitly accept an edge


def test_foreign_equality_cannot_supply_admission():
    p=(offer('R1','F1'),);a=grant(p[0])
    class Foreign:
        def __eq__(self,other):raise AssertionError('foreign equality consulted')
        def __hash__(self):raise AssertionError('foreign hash consulted')
    assert read(p,(a,),(Foreign(),)).unadmitted==(('R1','F1'),)
    assert read(p,(a,),(replace(a,warrant='different warrant'),)).edges==()
    assert read(p,(a,),(replace(a,rationale='different rationale'),)).edges==()


def test_legacy_bijective_incidence_and_independent_single_material():
    p=(offer('R1','F1'),offer('R2','F2'));a=tuple(map(grant,p))
    rel=read(p,a,a)
    assert rel.edges==a and rel.unsearched==(('R1','F2'),('R2','F1'))
    p=(offer('R1','F1'),offer('R2','F1'));a=tuple(map(grant,p))
    rel=compile_relation(R,('F1',),p,a,admitted=a)
    assert rel.edges==a and not rel.unsearched and not rel.unadmitted


@pytest.mark.parametrize('fault',['duplicate_candidate','unknown_rival','unknown_material','prewarranted','empty_rationale','changed_rationale','changed_id','duplicate_acceptance','empty_warrant','wrong_type','foreign_census','duplicate_census','budget','boolean_budget'])
def test_invalid_grammar_refused(fault):
    p=(offer('R1','F1'),offer('R2','F1'),offer('R1','F2'));a=tuple(map(grant,p));r=R;m=M;budget=64
    if fault=='duplicate_candidate':p+=p[:1]
    if fault=='unknown_rival':p=(replace(p[0],rival_id='unknown'),*p[1:])
    if fault=='unknown_material':p=(replace(p[0],material_id='unknown'),*p[1:])
    if fault=='prewarranted':p=(grant(p[0]),*p[1:])
    if fault=='empty_rationale':p=(replace(p[0],rationale=''),*p[1:])
    if fault=='changed_rationale':a=(replace(a[0],rationale='changed'),*a[1:])
    if fault=='changed_id':a=(replace(a[0],material_id='F2'),*a[1:])
    if fault=='duplicate_acceptance':a=(a[0],a[0],a[2])
    if fault=='empty_warrant':a=(p[0],*a[1:])
    if fault=='wrong_type':p=tuple(dict(rival_id=e.rival_id,material_id=e.material_id) for e in p)
    if fault=='foreign_census':r=list(R)
    if fault=='duplicate_census':m=('F1','F1')
    if fault=='budget':budget=2
    if fault=='boolean_budget':budget=True
    with pytest.raises(Held):compile_relation(r,m,p,a,admitted=a,edge_budget=budget)


def test_all_256_candidate_and_admission_subsets_conserve_census():
    for candidate_mask in range(16):
        p=tuple(offer(*pair) for i,pair in enumerate(PAIRS) if candidate_mask>>i&1)
        a=tuple(map(grant,p))
        for admission_mask in range(16):
            admitted=tuple(grant(offer(*pair)) for i,pair in enumerate(PAIRS) if admission_mask>>i&1)
            rel=read(p,a,admitted)
            actual={(e.rival_id,e.material_id) for e in rel.edges}
            unsearched=set(rel.unsearched);unadmitted=set(rel.unadmitted)
            assert not actual&unsearched and not actual&unadmitted and not unsearched&unadmitted
            assert actual|unsearched|unadmitted==set(PAIRS)
            for i,pair in enumerate(PAIRS):
                assert (pair in actual)==bool(candidate_mask>>i&1 and admission_mask>>i&1)
                assert (pair in unsearched)==(not candidate_mask>>i&1)
                assert (pair in unadmitted)==bool(candidate_mask>>i&1 and not admission_mask>>i&1)


def test_maximal_census_and_offer_budget_no_silent_truncation():
    r=tuple('R'+str(i) for i in range(8));m=tuple('F'+str(i) for i in range(8))
    p=tuple(offer(*pair) for pair in product(r,m));a=tuple(map(grant,p))
    rel=compile_relation(r,m,p,a,admitted=a)
    assert len(rel.edges)==64 and not rel.unsearched and not rel.unadmitted
    rel=compile_relation(r,m,p[:1],a[:1],admitted=a[:1],edge_budget=1)
    assert len(rel.edges)==1 and len(rel.unsearched)==63 and not rel.unadmitted
    with pytest.raises(Held):compile_relation(r,m,p,a,admitted=a,edge_budget=63)
