from fractions import Fraction as F
from itertools import product
import pytest
from B55_CONCEPT_FRACTURES import fracture


DOM={'A':('a','b','c'),'Y':(0,1),'Z':(0,1),'X':(0,1)}


def run(rows,**kw):
    return fracture(rows,('A','Y','Z','X'),'A',('Y','Z'),('X',),DOM,
                    (('a','b','c'),),**kw)


def parity():
    return [((a,y,y^(a=='b'),x),2) for a,y,x in product(DOM['A'],(0,1),(0,1))]


def test_equal_marginals_hide_joint_concept_fracture():
    result=run(parity())
    assert result.proposed==( ('a','c'),('b',) )
    assert len(result.fractures)==4 and not result.unresolved_pairs
    assert all(f.joint_tv==1 and f.marginal_tv==( ('Y',0),('Z',0) ) for f in result.fractures)
    assert result.excess_brier==F(2,9) and result.cases==24
    assert len(result.profiles)==6 and all(len(p[2])==4 for p in result.profiles)


def test_incomplete_state_is_not_equivalent_or_zero():
    rows=[r for r in parity() if not (r[0][0]=='c' and r[0][-1]==1)]
    result=run(rows)
    assert result.complete_states==('a','b')
    assert result.proposed==( ('a',),('b',),('c',) )
    assert len(result.unresolved_pairs)==2
    assert all(r[-1]==((1,),) for r in result.unresolved_pairs)
    assert dict(next(p[2] for p in result.profiles if p[:2]==('c',(1,))))==dict.fromkeys(product((0,1),repeat=2),0)


def test_no_false_revision_if_profiles_are_equal():
    rows=[((a,y,y,x),2) for a,y,x in product(DOM['A'],(0,1),(0,1))]
    result=run(rows)
    assert result.proposed==( ('a','b','c'), )
    assert result.excess_brier==0 and not result.fractures


def test_contextual_fracture_without_pooled_fracture():
    rows=[((a,y,y^(x^(a=='b')),x),2) for a,y,x in product(DOM['A'],(0,1),(0,1))]
    assert run(rows).proposed==( ('a','c'),('b',) )
    pooled=fracture(rows,('A','Y','Z','X'),'A',('Y','Z'),(),{k:v for k,v in DOM.items() if k!='X'},(('a','b','c'),))
    assert not pooled.fractures and pooled.excess_brier==0


def test_conservation_denial_and_bound():
    with pytest.raises(ValueError,match='cell bound'): run(parity(),max_cells=23)
    with pytest.raises(ValueError,match='comparison bound'): run(parity(),max_comparisons=5)
    with pytest.raises(ValueError,match='unclassified'): run([(('a',2,0,0),1)])
    with pytest.raises(ValueError,match='invalid count'): run([(('a',1,0,0),True)])
    with pytest.raises(ValueError,match='partition'): fracture(parity(),('A','Y','Z','X'),'A',('Y','Z'),('X',),DOM,(('a','a'),('b','c')))
    r=run(parity()); assert sum(n for _,_,p in r.profiles for _,n in p)==r.cases


def test_actual_retained_owner_joint_profile(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    from B55_CONCEPT_FRACTURES import fracture_study
    from mastra.predict import cells
    e=acquire(tmp_path,'ALIGNED'); s=study(e)
    p=s.learn('XWYZ'); e['path'].unlink()
    rows=cells(s._read(p.axes)['answer'])
    dom={a:tuple(dict.fromkeys(r[i] for r,n in rows)) for i,a in enumerate(p.axes)}
    got=fracture_study(s,p.axes,'X',('Y','Z'),('W',),dom,(dom['X'],))
    r=got['revision']
    assert got['receipt']==p.receipt.ref and r.cases==16
    assert len(r.proposed)==2 and all(f.joint_tv==1 for f in r.fractures)
    assert all(all(v==0 for _,v in f.marginal_tv) for f in r.fractures) and s.calls==0
