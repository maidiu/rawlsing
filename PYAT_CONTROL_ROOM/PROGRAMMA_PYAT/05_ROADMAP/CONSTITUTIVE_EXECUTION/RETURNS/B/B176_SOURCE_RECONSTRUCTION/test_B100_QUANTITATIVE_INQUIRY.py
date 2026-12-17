from fractions import Fraction as F
from dataclasses import replace
import pytest
from B100_QUANTITATIVE_INQUIRY import policy,certify,verify
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup,train,AX


def fixture(**opts):
    g,a,b=setup(); frozen=train(g,a,b)['frozen']; row,n=b[0]; b=[(row,n-1),((*row[:-1],None),1),*b[1:]]
    args=(frozen,('v0','v1'),a,b,AX)
    k=dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),field_costs={a:F(1) for a,_ in g.domains},sizes=(1,),max_order=1,depth=1); k.update(opts)
    return args,k


def test_single_unknown_discriminates_local_and_difference_bands(monkeypatch):
    args,opts=fixture(); p=policy(*args,**opts); q=p['root']; assert q['guaranteed'] and q['selected']['scoped'].offer.fields==('Y',)
    assert q['best_cost']==q['worst_cost']==1
    c=certify(p,*args,**opts)['certificate']
    def fail(*a,**kw): raise AssertionError('adaptive search called')
    import B100_QUANTITATIVE_INQUIRY as b
    import B83_ATTEMPT_AWARE_POLICY as a
    monkeypatch.setattr(b,'_search',fail); monkeypatch.setattr(a,'successor',fail)
    assert verify(c,*args,**opts)


def test_nonresponse_and_spent_rights():
    args,opts=fixture(minimum_fraction=F(0)); p=policy(*args,**opts); assert not p['root']['guaranteed']
    child=next(v for a,v in p['root']['trials'][0]['branches'] if a==(1,0,0))
    assert any(spent==('Y',) for f in child['attempt_groups'] for (r,spent),n in f)
    with pytest.raises(ValueError,match='no selected guarantee'): certify(p,*args,**opts)


def test_quantitative_receipt_changes_and_caps():
    args,opts=fixture(); p=policy(*args,**opts); c=certify(p,*args,**opts)['certificate']; t,o,bs=c.proof
    assert not verify(replace(c,proof=(t,o,bs[:-1])),*args,**opts)
    assert not verify(c,*args,**{**opts,'minimum_fraction':F(0)})
    assert not verify(c,*args,proof_options={'query_cap':1},**opts)
    f,n,*rest=args; assert not verify(c,replace(f,digest='other'),n,*rest,**opts)
    assert policy(*args,**{**opts,'depth':0,'proof_options':{'query_cap':1}})['root']['status']=='HELD'


def test_nonoutcome_unknown_is_not_implicit_completion():
    args,opts=fixture(); f,n,a,b,axes=args; row,count=b[0]; b=[((None,*row[1:]),count),*b[1:]]
    q=policy(f,n,a,b,axes,**{**opts,'depth':0})['root']
    assert q['status']=='HELD' and q['assessment']['reason']=='NONOUTCOME_UNKNOWN'
