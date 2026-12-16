from fractions import Fraction as F
from dataclasses import replace
from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,Request,align,receive
from B79_RELATIONAL_TRANSFER import compare
import pytest


def fixture():
    axes=('context','x','y'); d={a:(0,1) for a in axes}
    mapping=Correspondence(('left',),('right',),tuple((a,b,(('zero',0),('one',1))) for a,b in zip(axes,('c','a','b'))),'modeled common grammar')
    left=[((0,0,0),9),((0,1,0),1),((1,0,1),1),((1,1,1),9)]
    right=[(('one','zero','zero'),1),(('zero','one','zero'),9),(('one','zero','one'),9),(('zero','one','one'),1)]
    # right rows are explicitly ordered by y,x,context, not source order.
    right=[(('zero','zero','zero'),1),(('zero','one','zero'),9),(('one','zero','one'),9),(('one','one','one'),1)]
    return axes,d,mapping,left,right


def test_bijective_alignment_preserves_counts_and_relational_contrast():
    a,d,x,l,r=fixture(); ll,n=align(l,a,a,d); rr,m=align(r,('b','a','c'),a,d,x)
    assert n==m==20
    q=compare(ll,rr,a,('context',),'x','y',d,(1,),(1,),left_n=n,right_n=m)
    assert q['pooled_change'].low==F(-8,5) and q['standardized_change'].low==0


def test_no_silent_alias_unmapped_or_partial_case():
    a,d,x,l,r=fixture(); bad=replace(x,roles=x.roles[:2]+(('y','a',(('zero',0),('one',1))),))
    with pytest.raises(ValueError,match='aliased'): align(r,('b','a','c'),a,d,bad)
    bad=replace(x,roles=x.roles[:2]+(('y','b',(('zero',0),('one',0))),))
    with pytest.raises(ValueError,match='bijective'): align(r,('b','a','c'),a,d,bad)
    with pytest.raises(ValueError,match='unmapped'): align([((None,'zero','zero'),1)],('b','a','c'),a,d,x)
    with pytest.raises(ValueError,match='unmapped'): align([((True,0,0),1)],a,a,d)


def test_exact_actual_retained_contextual_batch(tmp_path):
    # Actual retained B08-generated products via D55's incumbent fixture.
    from test_D55_ACTUAL_STUDY_TRANSFER import sources
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    a,b,c=sources(tmp_path); s,p,dom=a
    roles=('X','W','Y','P'); read=s._scientific_panel(p.axes)
    requests=[]
    for t,q,_ in (b,c):
        pin=t._scientific_panel(q.axes)[0]
        x=Correspondence(read[0],pin,tuple((k,k,tuple((v,v) for v in dom[k])) for k in roles),'generated fixture state correspondence')
        requests.append(Request(t,q.axes,x))
    def run(reqs=tuple(requests)):
        return receive(s,p.axes,read[0],reqs,roles,dom,'Y','P',(dom['Y'][1],),(dom['P'][1],),context=('X','W'))
    v=run(); assert len(v['comparisons'])==2
    for t in v['comparisons']: assert t['observed_complete_case_n']==(16,16)
    assert v['comparisons'][0]['assessment']['pooled_change'].low==0
    assert v['comparisons'][1]['assessment']['pooled_change'].low!=0
    assert all(t[0].calls==0 for t in (a,b,c))
    with pytest.raises(Held,match='distinct'): run((requests[0],requests[0]))
    resolver=c[0].acquired[0]._resolver; resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):run()
