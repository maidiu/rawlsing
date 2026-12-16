from dataclasses import replace
from fractions import Fraction as F
from B71_JOINT_INQUIRY import Rival
from B73_ADAPTIVE_JOINT_POLICY import policy
from B75_POLICY_CERTIFICATES import certify,verify,Limits
from test_B69_CONCLUSION_FEASIBILITY import fixture


def example(n=3,**kwargs):
    f,t,r,a,m=fixture(n); rs=(Rival('a',((0,'REPLICATE',None),)),Rival('b',((1,'REPLICATE',None),)))
    opts=dict(eligible_n=n,field_costs={'a':F(1)},sizes=(1,),max_order=1,depth=n)
    opts.update(kwargs); args=(f,t,r,a,m,rs)
    p=policy(*args,**opts); return p,args,opts


def test_proof_replays_without_policy_or_solver_search(monkeypatch):
    p,args,opts=example(); c=certify(p,*args,**opts)
    assert c['status']=='CERTIFIED' and c['best_cost']==2 and c['worst_cost']==3
    import B75_POLICY_CERTIFICATES as b
    monkeypatch.setattr(b,'prove',lambda *a,**k: (_ for _ in ()).throw(AssertionError('search called')))
    assert verify(c,*args,**opts)


def test_tampered_branch_cost_and_answer_cover():
    p,args,opts=example(); c=certify(p,*args,**opts); tag,o,states,branches=c['proof']
    assert not verify(dict(c,proof=(tag,o,states,branches[:-1])),*args,**opts)
    assert not verify(dict(c,proof=(tag,o,states,(branches[0],branches[0]))),*args,**opts)
    assert not verify(dict(c,proof=(tag,replace(o,cost=F(1,2)),states,branches)),*args,**opts)
    assert not verify(dict(c,worst_cost=F(2)),*args,**opts)


def test_tampered_leaf_and_complement_evidence():
    p,args,opts=example(1); c=certify(p,*args,**opts); tag,o,states,branches=c['proof']; a,leaf=branches[0]; _,labels,e=leaf
    forged=('LEAF',labels,tuple((x[0],) for x in e))
    assert not verify(dict(c,proof=(tag,o,states,((a,forged),branches[1]))),*args,**opts)
    assert not verify(dict(c,proof=(tag,o,states,((a,('LEAF',labels,tuple((None,) for _ in e))),branches[1]))),*args,**opts)


def test_caps_and_nonunique_goals():
    p,args,opts=example(); assert certify(p,*args,**opts,limits=Limits(proofs=1))['status']=='HELD'
    c=certify(p,*args,**opts); assert not verify(c,*args,**opts,limits=Limits(answers=1))
    p,args,opts=example(2); c=certify(p,*args,**opts); assert not verify(c,*args,**dict(opts,goal='UNIQUE'))
