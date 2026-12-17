from itertools import product
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C94_SITUATED_REPRODUCTION import prepare,receive,dependencies
from C70_CONSTITUTIVE_RECIPIENT import _root_fields
from C101R_JOINT_DISTRIBUTION import read
from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture


def test_joint_distribution_preserves_competition_shared_cost_and_bearer_burdens():
    import z3 as z
    q,ad=fixture();p=prepare(q,admitted=ad);ad=(*ad,*dependencies(p))
    i=receive(p,admitted=ad,withdrawals=((),('company',)),warrant='independent distribution question');ad=(*ad,i)
    r=read(i,admitted=ad);assert r.state=='COMPLETE_BOUNDED_JOINT_DISTRIBUTION'
    assert r.selected is None and r.probability is None
    base,withdrawn=r.cases;assert base.capacity==(2,2) and withdrawn.capacity==(0,0)
    assert all('absent' not in o.attained and not {'child','elder'}<=set(o.attained) for o in base.outcomes)
    assert any(o.attained==('work-care','child') and ('worker',3) in o.burdens and ('common-hours',2,2) in o.gross for o in base.outcomes)
    assert any(o.attained==('work-care','elder') or o.attained==('elder',) for o in base.outcomes)
    assert all(not o.attained for o in withdrawn.outcomes)
    f,_,_,_= _root_fields(q.root,ad,{})[0][0]
    for case in r.cases:
        oracle=set();keys=tuple(f.rules)
        for bits in product((False,True),repeat=len(keys)):
            chosen=tuple(sorted(k for k,b in zip(keys,bits) if b))
            if any(k not in f.committed and set(case.withdrawn)&set(f.rules[k].veto) for k in chosen):continue
            if f._sat(*(f.choices[k]==b for k,b in zip(keys,bits))):oracle.add(chosen)
        actual=[s for o in case.outcomes for s in o.schedules]
        assert len(actual)==len(set(actual)) and set(actual)==oracle
    assert read(i,admitted=ad,schedule_budget=1).state=='UNSEARCHED_SCHEDULE_BUDGET'
    assert not read(i,admitted=ad,schedule_budget=1).cases
    with pytest.raises(DiscoveryHold):read(i,admitted=tuple(x for x in ad if x!=q.root.components[1].identities))


def test_unknown_access_retained_as_contingent_not_known_or_zero():
    from test_C94_SITUATED_REPRODUCTION import fixture as local_fixture
    q,ad=local_fixture();p=prepare(q,admitted=ad);ad=(*ad,*dependencies(p))
    i=receive(p,admitted=ad,withdrawals=((),),warrant='independent unknown access question');ad=(*ad,i)
    case,=read(i,admitted=ad).cases
    assert case.capacity==(2,2)
    assert any(o.unresolved and ('other',2) in o.burdens for o in case.outcomes)
    assert any(not o.unresolved and 'elder-care' in o.attained for o in case.outcomes)
    assert all('unserved-care' not in o.attained for o in case.outcomes)
