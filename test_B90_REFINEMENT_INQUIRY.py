from fractions import Fraction as F
from B78_COMPOSITION_TRANSFER import Interval
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
from B89_REFINEMENT_RIVALS import compile
from B90_REFINEMENT_INQUIRY import policy
from test_B89_REFINEMENT_RIVALS import setup,frames,AX


def majority(**kw):
    p=FrozenLaw(('t0','t1'),'generated',('C',),'X','Y',tuple((a,(0,1)) for a in 'CXY'),(1,),(1,),(LocalClaim((0,),'POSITIVE',Interval(F(1),F(1)),()),),F(),())
    g=compile(p,())['grammar']; a=[((0,0,0),1),((0,1,None),3)]; b=[((0,0,0),1),((0,1,0),1),((0,1,1),1)]
    opts=dict(left_n=4,right_n=3,field_costs={k:F(1) for k in 'CXY'},sizes=(1,),max_order=1,depth=3); opts.update(kw)
    return policy(g,('v0','v1'),a,b,tuple('CXY'),**opts)


def test_shared_adaptive_majority_and_nonresponse():
    r=majority(); p=r['root']; assert p['guaranteed'] and p['exhaustive'] and p['best_cost']==2 and p['worst_cost']==3
    r=majority(minimum_fraction=F(0)); assert not r['root']['guaranteed']
    assert majority(goal='UNIQUE')['root']['guaranteed']


def test_refined_law_complete_case_necessities_not_unique():
    _,g=setup(); a,b=frames(); opts=dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),field_costs={k:F(1) for k,_ in g.domains},sizes=(1,),max_order=1,depth=1)
    r=policy(g,('v0','v1'),a,b,AX,**opts)['root']; assert r['status']=='STOP'
    d=dict(r['classification']); assert d['parent:local']==d['refinement0:local']=='NECESSARY'
    assert policy(g,('v0','v1'),a,b,AX,goal='UNIQUE',**opts)['root']['status']=='SETTLED_NONUNIQUE'


def test_shared_partial_rival_measurement():
    _,g=setup(); a,b=frames(); row,n=b[0]; b=[(row,n-1),((*row[:-1],None),1),*b[1:]]
    opts=dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),field_costs={k:F(1) for k,_ in g.domains},sizes=(1,),max_order=1,depth=1)
    r=policy(g,('v0','v1'),a,b,AX,**opts)['root']; assert r['guaranteed'] and r['selected']['scoped'].offer.fields==('Y',)
    assert not policy(g,('v0','v1'),a,b,AX,minimum_fraction=F(0),**opts)['root']['guaranteed']


def test_solver_cap_not_exhaustive_at_horizon():
    q=majority(depth=0,assessment_options={'allocation_cap':1})['root']
    assert q['status']=='HELD' and not q['exhaustive']
