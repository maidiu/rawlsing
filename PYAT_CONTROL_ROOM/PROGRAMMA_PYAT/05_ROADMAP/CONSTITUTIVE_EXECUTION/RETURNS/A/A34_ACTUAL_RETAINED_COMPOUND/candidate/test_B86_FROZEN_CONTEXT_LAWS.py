from fractions import Fraction as F
from B86_FROZEN_CONTEXT_LAWS import freeze,evaluate
from test_B80_COMPOSITION_DISCOVERY import rows,AX,DOM
import pytest


def make(a=None,b=None,**kw):
    if a is None: a,b=rows()
    opts=dict(max_order=2,scope_budget=6); opts.update(kw)
    return freeze(('train0','train1'),a,b,AX,('C','D','N'),'K','X','Y',DOM,(1,),(1,),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**opts)


def test_frozen_higher_order_law_and_adverse_later_pair():
    law=make()['law']; assert law.context==('C','D') and len(law.claims)==4
    assert all(c.direction=='ZERO' for c in law.claims)
    a,b=rows(); opts=dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b))
    good=evaluate(law,('next0','next1'),a,b,AX,**opts)
    bad=[((*r[:-1],r[-2]),n) for r,n in b]
    adverse=evaluate(law,('later0','later1'),a,bad,AX,**opts)
    assert good['law']==adverse['law']==law
    assert good['attenuation']=='REPLICATED' and all(v=='REPLICATED' for _,_,v in good['local'])
    assert adverse['attenuation']=='CONTRADICTED' and all(v=='CONTRADICTED' for _,_,v in adverse['local'])


def test_unstable_training_does_not_freeze():
    a,b=rows(True); assert make(a,b)['status']=='NO_STABLE_NOMINATION'
    assert make(minimum_gain=F(2))['law'] is None


def test_digest_and_no_train_frame_reuse():
    a,b=rows(); law=make(a,b)['law']; assert make(list(reversed(a)),b)['law'].digest==law.digest
    assert make([(r,n*2) for r,n in a],b)['law'].digest!=law.digest
    with pytest.raises(ValueError,match='new declared'): evaluate(law,('train0','new'),a,b,AX,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b))


def test_unknown_outcome_is_unresolved_and_absent_support_held():
    law=make()['law']; a,b=rows()
    missing=[((*r[:-1],None),n) if r[:2]==(0,0) else (r,n) for r,n in b]
    q=evaluate(law,('next0','next1'),a,missing,AX,left_n=sum(n for _,n in a),right_n=sum(n for _,n in missing))
    assert next(v for c,_,v in q['local'] if c.context==(0,0))=='UNRESOLVED'
    absent=[(r,n) for r,n in b if not(r[:2]==(0,0) and r[-2]==1)]
    q=evaluate(law,('next0','next1'),a,absent,AX,left_n=sum(n for _,n in a),right_n=sum(n for _,n in absent))
    assert q['attenuation']=='HELD_COMPARABILITY' and next(v for c,_,v in q['local'] if c.context==(0,0))=='HELD_SUPPORT'


def test_missing_conditioning_not_imputed():
    law=make()['law']; a,b=rows(); b=[((None,*r[1:]),n) for r,n in b]
    q=evaluate(law,('next0','next1'),a,b,AX,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b)); assert q['status']=='HELD'
