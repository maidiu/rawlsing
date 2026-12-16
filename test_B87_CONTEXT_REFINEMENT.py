from itertools import product
from fractions import Fraction as F
from B87_CONTEXT_REFINEMENT import refine,validate
from test_B86_FROZEN_CONTEXT_LAWS import make
import pytest
AX=('C','D','E','N','K','X','Y'); DOM={a:(0,1) for a in AX}


def frames(flip=False):
    # All contexts and exposure arms balanced. Earlier rates independent
    # of X; later X->Y relation is opposite across E. Coarse change remains
    # zero, while E-local changes are +1/-1 (or reversed in adverse pair).
    a=[]; b=[]
    for c,d,e,n,k,x in product(range(2),repeat=6):
        a.append(((c,d,e,n,k,x,c^d),10))
        b.append(((c,d,e,n,k,x,x^e^int(flip)),10))
    return a,b


def run(**opts):
    p=make()['law']; a,b=frames(); k=dict(max_order=1,scope_budget=2); k.update(opts)
    return refine(p,('rev0','rev1'),a,b,AX,('E','N'),'K',DOM,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**k)


def test_refinement_distinguishes_valid_coarse_law_from_uniform_extension():
    q=run(); assert len(q['proposals'])==1
    law=q['proposals'][0]; assert law.scope==('C','D','E') and len(law.claims)==8
    assert all(v=='REPLICATED' for _,_,v in q['parent_comparison']['local'])
    # Coarse attenuation is not reproduced, but its local zero-change
    # claims survive. The newly asserted uniform fine-scale rival fails.
    assert all(f[1][0]==0 and f[2][1:]==(0,0) for f in law.held_scores)
    assert {s for _,s,_ in law.claims}=={'POSITIVE','NEGATIVE'}
    assert not q['candidates'][1]['improves_uniform_extension']


def test_separate_validation_and_adverse_preserve_refinement():
    law=run()['proposals'][0]; a,b=frames(); opts=dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b))
    good=validate(law,('v0','v1'),a,b,AX,**opts)
    bad=validate(law,('w0','w1'),*frames(True),AX,**opts)
    assert good['law']==bad['law']==law
    assert all(x[-1]=='REPLICATED' for x in good['local']) and all(x[-1]=='CONTRADICTED' for x in bad['local'])
    assert all(v=='REPLICATED' for _,_,v in bad['parent_comparison']['local'])
    with pytest.raises(ValueError,match='separate validation'): validate(law,('rev0','v1'),a,b,AX,**opts)


def test_scope_budget_and_work_hold():
    q=run(scope_budget=1); assert q['census']==((1,1,1),) and len(q['proposals'])==1
    q=run(work_cap=1); assert len(q['held'])==2 and not q['proposals']


def test_missing_subcontext_is_not_observed_zero():
    law=run()['proposals'][0]; a,b=frames(); b=[(r,n) for r,n in b if not(r[:3]==(0,0,0) and r[-2]==1)]
    q=validate(law,('v0','v1'),a,b,AX,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b))
    assert next(v[-1] for v in q['local'] if v[0]==(0,0,0))=='HELD_SUPPORT'
