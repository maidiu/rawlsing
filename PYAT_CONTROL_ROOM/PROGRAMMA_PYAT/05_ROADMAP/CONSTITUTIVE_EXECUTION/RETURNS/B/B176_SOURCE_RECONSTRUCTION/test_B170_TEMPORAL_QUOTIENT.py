from copy import deepcopy
from dataclasses import replace
import json
import random
import pytest
from B155_OBSERVATION_SCIENCE import ScienceHold
import B169_TEMPORAL_MECHANISMS as exhaustive
import B170_TEMPORAL_QUOTIENT as compact
from test_B169_TEMPORAL_MECHANISMS import fixture


def test_actual_owner_same_scientific_outputs_and_witnesses():
    q,f,ad,p,rows=fixture()
    a=exhaustive.abduct(q,f,p,admitted=ad);b=compact.abduct(q,f,p,admitted=ad)
    assert a.candidates==b.candidates and a.probe_labels==b.probe_labels
    assert compact.verify(b,f,admitted=ad)==b
    assert [x[1] for x in b.metrics]==[2,2]
    after=f.revoke(rows[1].id)
    assert compact.abduct(q,after,p,admitted=ad).candidates==exhaustive.abduct(q,after,p,admitted=ad).candidates
    with pytest.raises(ScienceHold):compact.verify(b,after,admitted=ad)


def test_exact_compression_beyond_exhaustive_path_budget():
    q,f,ad,p,_=fixture()
    for m in p['rivals']:
        m['drivers']=[dict(name='external'+str(i),meaning='unresolved drive',domain=[False,True]) for i in range(8)]
    with pytest.raises(ScienceHold,match='history budget'):exhaustive.abduct(q,f,p,admitted=ad)
    b=compact.abduct(q,f,p,admitted=ad)
    for name,total,sizes,visits,work in b.metrics:
        assert total==131072 and max(sizes)<=2 and visits=={'feedback':1024,'stagnation':768}[name]
    assert [json.loads(c)['compatible'] for c in b.candidates]==[65536,0]
    assert sum(row[1] for row in json.loads(b.candidates[0])['joint_predictions'])==65536


def test_prefix_vector_keeps_histories_distinct_after_state_reconvergence():
    q,f,ad,p,_=fixture()
    # The two initial control values create different observations at t0,
    # even though the state becomes identical at t1. Do not merge them.
    for m in p['rivals']:
        m['outputs']['p0']=['state','control']
        m['updates']={'stock':['const',1],'control':['const',True]}
    r=compact.abduct(q,f,p,admitted=ad)
    assert r.metrics[0][2]==(2,2,2)
    assert r.candidates==exhaustive.abduct(q,f,p,admitted=ad).candidates


def test_exact_caps_not_empirical_absence():
    q,f,ad,p,_=fixture()
    for limits in (compact.Limits(frontier_cap=1),compact.Limits(work_cap=1)):
        with pytest.raises(ScienceHold,match='unsearched'):compact.abduct(q,f,p,admitted=ad,limits=limits)
    r=compact.abduct(q,f,p,admitted=ad)
    with pytest.raises(ScienceHold):compact.verify(replace(r,metrics=()),f,admitted=ad)


def test_200_random_dynamic_models_exact_exhaustive_differential():
    rng=random.Random(170);grades=('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','UNRESOLVED','CONFLICTED')
    for trial in range(200):
        def make(n):
            tables=[[rng.randrange(3) for _ in range(3)] for _ in range(2)]
            a,b=([['map',['state','x'],[[i,v] for i,v in enumerate(t)]] for t in tables])
            return dict(name=n,account='model',parameters=[dict(name='p',meaning='persistent',domain=[False,True])],drivers=[dict(name='d',meaning='varying',domain=[False,True])],states=[dict(name='x',meaning='state',domain=[0,1,2],initial=[0,1,2])],updates={'x':['if',['eq',['parameter','p'],['driver','d']],a,b]},outputs={'first':['eq',['state','x'],['const',1]],'middle':['eq',['state','x'],['const',2]],'last':['eq',['state','x'],['const',rng.randrange(3)]]})
        packet=dict(reason='rivals',rivals=[make('a'),make('b')]);by={'first':0,'middle':1,'last':2}
        models=exhaustive.compile_packet(packet,by);labels={k:rng.choice(grades) for k in by}
        a=exhaustive._kernel(models,(0,1,2),by,labels,32768)
        b,m=compact._kernel(models,(0,1,2),by,labels,compact.Limits())
        assert a==b,trial
