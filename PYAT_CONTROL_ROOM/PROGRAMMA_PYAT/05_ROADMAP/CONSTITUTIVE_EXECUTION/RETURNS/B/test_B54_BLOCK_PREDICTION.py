from fractions import Fraction as F
from itertools import product
import pytest
from B54_BLOCK_PREDICTION import assess


def run(rows,**kw):
    return assess(rows,('A','X','Y','D'),'Y',('A','X'),('D',),({1},{0}),
                  budget=kw.pop('budget',3),max_order=kw.pop('max_order',2),**kw)


def parity(flip=()):
    return [((a,x,a^x^(d in flip),d),10) for d,a,x in product(range(4),range(2),range(2))]


def test_hidden_interaction_transfers_to_held_contexts():
    result=run(parity())
    assert all(f.selected==('A','X') for f in result.folds)
    assert result.selected_loss==F(1,1024) and result.baseline_loss==F(1,4)
    assert result.cases==160
    assert all(f.unseen_n==0 for f in result.folds)


def test_held_context_change_does_not_leak_into_its_selection():
    original=run(parity()); changed=run(parity((3,)))
    a,b=original.folds[3],changed.folds[3]
    assert a.selected==b.selected and a.inner_losses==b.inner_losses
    assert b.selected_loss==F(961,1024)>b.baseline_loss
    assert b.baseline_loss==a.baseline_loss


def test_new_config_falls_back_to_training_baseline_and_is_counted():
    rows=[((a,0,a,d),10) for d,a in product(range(3),range(2))]
    rows.extend([((2,0,1,3),10),((3,0,0,3),10)])
    result=run(rows)
    f=result.folds[3]
    assert f.selected==('A',) and f.unseen_n==20
    assert f.selected_loss==f.baseline_loss==F(1,4)


def test_bounded_grammar_and_adverse_input():
    result=run(parity(),budget=2)
    assert result.visited_by_order==((1,1),(2,1))
    assert result.remaining_by_order==((1,1),(2,0))
    assert run(parity(),budget=0).selected_loss==F(1,4)
    with pytest.raises(ValueError,match='three positive'): run([r for r in parity() if r[0][-1]<2])
    with pytest.raises(ValueError,match='work bound'): run(parity(),max_work=1)
    with pytest.raises(ValueError,match='unclassified'): run([((0,0,2,0),1)])
    with pytest.raises(ValueError,match='invalid count'): run([((0,0,1,0),True)])


def test_outcome_specific_loss_preserved_with_absent_class():
    rows=[((0,0,0,d),2) for d in range(3)]
    result=run(rows)
    assert result.cases==6
    assert all(f.outcomes[1]==(1,0,None,None) for f in result.folds)
    assert all(f.outcomes[0][2]==f.selected_loss for f in result.folds)


def test_actual_retained_owner_block_assessment(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire
    from mastra.test_cycle import study
    from B54_BLOCK_PREDICTION import assess_study
    e=acquire(tmp_path,'ALIGNED'); s=study(e)
    p=s.learn('XWYZ'); e['path'].unlink()
    result=assess_study(s,p.axes,'Z',('Y',),('X','W'),budget=1,max_order=1)
    assert result['receipt']==p.receipt.ref and result['assessment'].cases==16
    assert len(result['assessment'].folds)==4 and s.calls==0
