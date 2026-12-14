from itertools import product
import pytest
import A20_TEMPORAL_JOINT_COURT as a
from rawlsing_next.pre553_empirical_objects import canonical_json
from mastra.history import Regime, backfill
from mastra.families import Event, Held, Inconsistent, match


def test_same_anchors_different_conversion_and_pre_anchor_history():
    l = a.from_counts("LEFT",{(0,0):2,(0,1):2})
    r = a.from_counts("RIGHT",{(0,0):2,(0,1):2})
    scope,ts = a.scope((0,1),1)
    _,p,reg = a.qualify(l,r,scope,ts)
    compare = lambda: a.compare(l,r,scope,p,reg)
    domain = tuple(canonical_json([[str(j)],[str(i)]]) for j,i in product(range(2),repeat=2))
    times = dict.fromkeys(("prior","left","middle","right"),domain)
    free = frozenset(product(domain,repeat=2))
    same = frozenset(zip(domain,domain))
    rupture = frozenset((s,domain[0]) for s in domain)
    def solve(first,second,last,event,given=match(),fn=compare):
        rules = [Regime(before,after,edge,"external scenario "+str(i))
                 for i,(before,after,edge) in enumerate(zip(times,list(times)[1:],(first,second,last)))]
        return backfill(fn,premise="hypothetical closed configuration paths",times=times,
                        left="left",right="right",regimes=rules,event=event,given=given)["answer"]
    change = Event(("left","right"),free-same)
    q = solve(free,free,free,change)
    assert (q.lower,q.upper)==(0,1)
    assert solve(free,same,same,change).upper==0
    earlier = match(prior=domain[1])
    assert solve(same,same,same,earlier,match(right=domain[1])).lower==1
    assert solve(same,rupture,free,earlier,match(right=domain[1])).lower==0
    assert solve(free,rupture,free,match(middle=domain[1])).upper==0
    with pytest.raises(Inconsistent):
        solve(free,rupture,same,change)
    _,bad,registry = a.qualify(l,r,scope,ts,fail=(a.C.CANDIDATE_MINIMUM_SURFACES[0],))
    with pytest.raises(Held):
        solve(same,same,same,change,fn=lambda:a.compare(l,r,scope,bad,registry))
