from dataclasses import replace
from B89_REFINEMENT_RIVALS import compile,assess
from test_B87_CONTEXT_REFINEMENT import run,frames,AX
import pytest


def setup():
    r=run()['proposals'][0]; g=compile(r.parent,(r,))['grammar']; return r,g


def evaluate(g,flip=False,**opts):
    a,b=frames(flip); return assess(g,('v0','v1'),a,b,AX,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**opts)['assessment']


def test_whole_law_rivals_and_valid_parent_coexist():
    r,g=setup(); q=evaluate(g); d={r.name:s for r,s,_,_ in q['classification']}
    assert d['parent:local']==d['refinement0:local']=='NECESSARY'
    assert d['refinement0:uniform_parent']==d['refinement0:reversed']=='IMPOSSIBLE'
    assert ('parent:reversed','EXPLICIT_REVERSAL_RIVAL') in dict(g.aliases)['parent:local']
    d={r.name:s for r,s,_,_ in evaluate(g,True)['classification']}
    assert d['parent:local']==d['refinement0:reversed']=='NECESSARY'
    assert d['refinement0:local']=='IMPOSSIBLE'


def test_unknown_counts_joint_not_posthoc_reselection():
    r,g=setup(); a,b=frames(); b=[(r,n) if r[:3]!=(0,0,0) else ((*r[:-1],None),1) for r,n in b]
    q=assess(g,('v0','v1'),a,b,AX,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),allocation_cap=10000,pair_cap=100000)['assessment']
    assert q['status']=='ASSESSED'
    d={r.name:s for r,s,_,_ in q['classification']}
    assert d['refinement0:local'] in ('CONTINGENT','NECESSARY')
    assert d['refinement0:reversed']=='IMPOSSIBLE'


def test_caps_alias_and_atomic_whole_law():
    r,g=setup(); assert compile(r.parent,(r,),scope_cap=3)['reason']=='SCOPE_CAP'
    v=compile(r.parent,(r,),rival_budget=3)['grammar']
    assert v.unvisited>0 and len(v.rivals[0].requirements)==len(r.parent.claims)
    assert len(v.rivals[1].requirements)==len(r.claims)
    with pytest.raises(ValueError,match='duplicate'): compile(r.parent,(r,r))


def test_changed_grammar_and_training_pair_refused():
    r,g=setup(); a,b=frames(); opts=dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b))
    with pytest.raises(ValueError,match='compiled'): assess(replace(g,rivals=g.rivals[:-1]),('v0','v1'),a,b,AX,**opts)
    with pytest.raises(ValueError,match='separate validation'): assess(g,('rev0','v1'),a,b,AX,**opts)
