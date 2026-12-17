from fractions import Fraction as F
from itertools import product
from dataclasses import replace
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
from B89_REFINEMENT_RIVALS import compile
from B87_CONTEXT_REFINEMENT import Refinement
from B99_FROZEN_QUANTITATIVE_BANDS import FrozenBands,Band
from B78_COMPOSITION_TRANSFER import Interval
from B112_QUANTITATIVE_SCOPE_QUOTIENT import certify_counts,verify
from B110_PARTIAL_ASSESSMENT_RECEIPTS import certify_counts as raw,verify as raw_verify
from B102_PROOF_WIRE import encode,decode
from test_B105_PARTIAL_QUANTITATIVE_LAWS import fixture


def irrelevant_grammar():
    old=fixture();p=old.grammar.parent
    d=dict(p.domains);d['Z']=(0,1,2)
    # Generated no-local-claim refinement extends the declared context but
    # contributes no scope. Its unresolved distinctions do not affect a law.
    ref=Refinement(p,('r0','r1'),'generated-no-Z-local-scope',p.context+('Z',),tuple((a,d[a]) for a in p.context+('Z',p.exposure,p.outcome)),(),())
    g=compile(p,(ref,))['grammar'];assert g.contexts==('C','Z') and g.scopes==old.grammar.scopes
    return replace(old,grammar=g)


def test_trillion_irrelevant_context_exact_universal_proof(monkeypatch):
    f=irrelevant_grammar();N=10**12;axes=tuple('CZXY');a=[((c,None,x,0),N) for c,x in product(range(2),repeat=2)];b=[((c,None,x,x^c),N) for c,x in product(range(2),repeat=2)]
    args=(f,('v0','v1'),a,b,axes);k=dict(left_n=4*N,right_n=4*N)
    assert raw(*args,**k)['status']=='HELD'
    q=certify_counts(*args,**k);assert q['status']=='VERIFIED' and q['assessment']['pairs']==1
    assert all(s=='NECESSARY' for n,s in q['labels'] if n.endswith(':inside'))
    import B98_QUANTITATIVE_RIVALS as m
    import B105_PARTIAL_QUANTITATIVE_LAWS as b105
    def fail(*a,**kw):raise AssertionError('solver/search called')
    monkeypatch.setattr(m,'query',fail);monkeypatch.setattr(m,'prove_box',fail);monkeypatch.setattr(b105,'classify',fail)
    c=q['receipt'];assert verify(decode(encode(c)),*args,**k)==q['labels']
    assert raw_verify(c,*args,**k) is None
    assert verify(replace(c,cover=()),*args,**k) is None


def test_quotient_labels_equal_raw_with_relevant_context_and_outcome_unknowns():
    f=fixture();axes=tuple('CXY');base=[((c,x,0),1) for c,x in product(range(2),repeat=2)];target=[((c,x,x^c),1) for c,x in product(range(2),repeat=2)]
    for u,v in product(((None,0,None),(0,None,None),(None,None,1)),((None,1,None),(0,1,None))):
        args=(f,('v0','v1'),base+[(u,1)],target+[(v,1)],axes);k=dict(left_n=5,right_n=5)
        q=certify_counts(*args,**k);r=raw(*args,**k)
        assert q['status']==r['status']=='VERIFIED' and q['labels']==r['labels']
        assert verify(q['receipt'],*args,**k)==q['labels']


def test_scope_relevant_unknown_keeps_caps_and_identity():
    f=fixture();N=10**12;a=[((None,0,0),N),((0,1,1),1)];b=[((0,0,0),1),((0,1,1),1)]
    q=certify_counts(f,('v0','v1'),a,b,tuple('CXY'),left_n=N+1,right_n=2);assert q['status']=='HELD' and q['census'][0]['reason']=='ALLOCATION_CAP'
    f=irrelevant_grammar();axes=tuple('CZXY');a=[((c,None,x,0),1) for c,x in product(range(2),repeat=2)];b=[((c,None,x,x^c),1) for c,x in product(range(2),repeat=2)];args=(f,('v0','v1'),a,b,axes);k=dict(left_n=4,right_n=4)
    c=certify_counts(*args,**k)['receipt'];assert verify(c,f,args[1],a[::-1],b[::-1],axes,**k)==c.labels
    changed=[((r[0],0,*r[2:]),n) for r,n in a];assert verify(c,f,args[1],changed,b,axes,**k) is None
    assert verify(c,*args,**k,allocation_options={'signature_cap':1}) is None
