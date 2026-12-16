from fractions import Fraction as F
from dataclasses import replace
from B90_REFINEMENT_INQUIRY import policy
from B91_REFINEMENT_POLICY_REPLAY import certify,verify
from test_B91_REFINEMENT_POLICY_REPLAY import majority
from test_B89_REFINEMENT_RIVALS import setup,frames,AX
import pytest


def test_trillion_unresolved_outcomes_robust_stop_and_replay():
    _,args,opts=majority(); g,n,_,_,axes=args; N=10**12
    args=(g,n,[((0,0,0),N),((0,1,0),N),((0,1,None),N)],[((0,0,0),N),((0,1,1),N)],axes)
    opts.update(left_n=3*N,right_n=2*N,depth=0)
    assert policy(*args,**opts)['root']['status']=='HELD'
    opts['method']='FIXED'; p=policy(*args,**opts); root=p['root']
    assert root['status']=='STOP' and root['assessment']['backend']=='FIXED' and root['assessment']['variables']==1
    c=certify(p,*args,**opts)['certificate']; assert c.worst_cost==0 and verify(c,*args,**opts)
    assert not verify(c,*args,**{**opts,'method':'EXHAUSTIVE'})


def test_auto_fallback_only_for_unknown_nonoutcome_roles():
    _,args,opts=majority(); g,n,a,b,axes=args; args=(g,n,[((None,0,0),1),a[1]],b,axes); opts['depth']=0
    q=policy(*args,method='AUTO',**opts)['root']['assessment']; assert q['backend']=='EXHAUSTIVE' and q['fallback']=='NONOUTCOME_UNKNOWN'
    q=policy(*args,method='FIXED',**opts)['root']; assert q['status']=='HELD' and q['assessment']['reason']=='NONOUTCOME_UNKNOWN'
    _,args,opts=majority(); q=policy(*args,method='AUTO',proof_options={'query_cap':1},**{**opts,'depth':0})['root']
    assert q['status']=='HELD' and q['assessment']['backend']=='FIXED' and not q['exhaustive']
    with pytest.raises(ValueError,match='unused'): policy(*args,proof_options={'query_cap':1},**opts)


def test_fixed_adaptive_and_checker_preserve_joint_refinement_labels():
    _,g=setup(); a,b=frames(); row,n=b[0]; b=[(row,n-1),((*row[:-1],None),1),*b[1:]]; args=(g,('v0','v1'),a,b,AX)
    opts=dict(left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),field_costs={k:F(1) for k,_ in g.domains},sizes=(1,),max_order=1,depth=1)
    ordinary=policy(*args,**opts)['root']; opts['method']='FIXED'; p=policy(*args,**opts); q=p['root']
    assert q['guaranteed'] and q['classification']==ordinary['classification'] and q['worst_cost']==ordinary['worst_cost']
    assert q['selected']['scoped']==ordinary['selected']['scoped']
    c=certify(p,*args,**opts)['certificate']; assert verify(c,*args,**opts)
    assert not verify(c,*args,proof_options={'query_cap':1},**opts)
    assert not policy(*args,minimum_fraction=F(0),**opts)['root']['guaranteed']


def test_method_and_cap_premises_bound_even_if_verdict_matches():
    p,args,opts=majority(method='AUTO'); c=certify(p,*args,**opts)['certificate']; assert verify(c,*args,**opts)
    assert not verify(c,*args,**{**opts,'method':'FIXED'})
    assert not verify(c,*args,proof_options={'step_cap':9999},**opts)
    assert not verify(replace(c,worst_cost=F(0)),*args,**opts)
