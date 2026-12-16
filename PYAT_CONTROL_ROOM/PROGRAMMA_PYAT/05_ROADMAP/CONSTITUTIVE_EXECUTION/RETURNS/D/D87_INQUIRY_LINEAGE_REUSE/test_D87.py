"""Full B122 lineages with actual B118 and incumbent count/proof excerpts.
Controlled constructor, leaf science, policy selection and receipt wire.
"""
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from json import dumps
from math import ceil
from statistics import median
from time import perf_counter
from types import ModuleType
import sys
import owner_excerpts as e


def module(name, **kw):
    m=ModuleType(name);m.__dict__.update(kw);sys.modules[name]=m


class Hybrid(e.Checker):
    constructed=0;walks=0;leaves=0
    def __init__(self,depth,*,minimum_fraction=F(1),cost_cap=None,node_cap=100000,answer_cap=100000):
        type(self).constructed+=1
        self.roles=tuple('ABCD'[:depth]);self.d={r:(0,1) for r in self.roles}
        self.costs={r:F(1) for r in self.roles};self.sizes=(1,);self.order=1
        self.minimum=minimum_fraction;self.depth=depth;self.cash=cost_cap
        self.n=(1,1);self.node_cap=node_cap;self.answer_cap=answer_cap;self.outcome_cap=16
        self.frames=({((None,)*depth,()):1},{((0,)*depth,()):1});self.nodes=self.answers=0;self.goal='DECISION'
        self.digest=sha256(repr((depth,minimum_fraction,cost_cap,node_cap,answer_cap)).encode()).hexdigest()
    def walk(self,*args):
        type(self).walks+=1;return super().walk(*args)
    def leaf(self,frames):
        type(self).leaves+=1
        # Controlled, deterministic leaf science. Count conservation itself is real.
        assert tuple(sum(f.values()) for f in frames)==self.n
        return 'NECESSARY'


def encode(v):return dumps(e._material(v),separators=(',',':')).encode()
e.encode=encode


def proof(c,frames,left,cash):
    # Test-only policy generator; exact owner walk independently checks it.
    if not left or cash==0:return ('LEAF','NECESSARY')
    for row,spent in frames[0]:
        for r,v in zip(c.roles,row):
            if v is None and r not in spent:
                o=e.ScopedOffer(e.Offer('measure:'+r,0,row,(r,),1,ceil(c.minimum),F(1)),spent)
                states=c.offer(frames,o,cash)
                branches=[]
                for ans in ((1,0,0),(0,1,0),(0,0,1)):
                    if 1-ans[0]<o.offer.minimum:continue
                    nxt=c.advance(frames,o,states,ans)
                    branches.append((ans,proof(c,nxt,left-1,None if cash is None else cash-1)))
                return ('OFFER',o,tuple(branches))
    return ('LEAF','NECESSARY')


def search(c,budget):
    p=proof(c,c.frames,c.depth,c.cash)
    # Independent checker called for costs outside the tested c counters.
    nodes,answers=c.nodes,c.answers
    a,b=c.walk(c.frames,p,c.depth,c.cash);c.nodes,c.answers=nodes,answers
    return {'root':{'guaranteed':True,'proof':p,'best_cost':a,'worst_cost':b}}

module('B84_ATTEMPT_POLICY_REPLAY',Certificate=e.Certificate,Hold=e.Hold)
module('B119_CONSERVED_REPLANNING',HybridContinuationChecker=Hybrid,install_state=e.install_state,search_checker=search,_verified=e._verified)
module('B106_PARTIAL_QUANTITATIVE_POLICY',_extract=lambda root,*a:root['proof'],CoverChecker=Hybrid,verify=lambda *a:False)
module('B91_REFINEMENT_POLICY_REPLAY',_material=e._material)
module('B83_ATTEMPT_AWARE_POLICY',project=e.project)
import B122_pre as old
import B122_post as new


def certificate(args,opts):
    c=Hybrid(*args,**opts);p=proof(c,c.frames,c.depth,c.cash)
    a,b=c.walk(c.frames,p,c.depth,c.cash)
    return e.Certificate(c.digest,p,a,b,c.nodes,c.answers)


def result(fn,*a,**kw):
    try:return 'ok',fn(*a,**kw)
    except (ValueError,e.Hold) as exc:return type(exc).__name__,str(exc)


def same(op,*a,**kw):
    x=result(getattr(old,op),*a,**kw);y=result(getattr(new,op),*a,**kw)
    assert x==y,(op,x,y);return y


def court():
    cases=0
    for depth in range(1,4):
        for min0 in (F(0),F(1)):
            for cash in (None,F(depth)):
                args=(depth,);opts=dict(minimum_fraction=min0,cost_cap=cash)
                cert=certificate(args,opts);chain=old.open_chain(cert,*args,**opts)
                assert new.open_chain(cert,*args,**opts)==chain
                todo=[chain];seen=set()
                while todo:
                    chain=todo.pop()
                    if chain in seen:continue
                    seen.add(chain);state=old.replay(chain,*args,**opts)
                    assert state==new.replay(chain,*args,**opts)
                    if state['status']=='NEXT_MEASUREMENT':
                        for ans in ((1,0,0),(0,1,0),(0,0,1),(1,1,0)):
                            z=same('advance',chain,state['next_offer'],ans,*args,**opts);cases+=1
                            if z[0]=='ok':
                                out=z[1];assert out['state']==old.replay(out['chain'],*args,**opts)
                                if out['state']['status']!='SETTLED':
                                    todo.append(out['chain'])
                                    for minimum in (F(0),min0,F(2)):
                                        q=same('replan',out['chain'],*args,revised_minimum=minimum,**opts);cases+=1
                                        if q[0]=='ok' and q[1]['status']=='CERTIFIED':
                                            assert q[1]['state']==old.replay(q[1]['chain'],*args,**opts)
                                            if minimum==F(0):todo.append(q[1]['chain'])
                    else:
                        z=same('replan',chain,*args,revised_minimum=F(0),**opts);cases+=1
                        # Breached policies can be replanned, but avoid repeated zero-progress branches.
                        if z[0]=='ok' and z[1]['status']=='CERTIFIED' and state['remaining_depth']:
                            todo.append(z[1]['chain'])
    print(f'{cases} full advance/replan differential state, certificate, cost and refusal comparisons')


def adverse():
    args=(4,);opts=dict(minimum_fraction=F(1),cost_cap=F(4))
    cert=certificate(args,opts);chain=old.open_chain(cert,*args,**opts);s=old.replay(chain,*args,**opts)
    chain=old.advance(chain,s['next_offer'],(0,1,0),*args,**opts)['chain']
    chain=old.replan(chain,*args,revised_minimum=F(1),**opts)['chain']
    s=old.replay(chain,*args,**opts)
    broken=(replace(chain,stages=chain.stages[::-1]),replace(chain,stages=(replace(chain.stages[0],minimum=F(0)),*chain.stages[1:])),replace(chain,stages=(chain.stages[0],replace(chain.stages[1],certificate=cert))))
    for b in broken:assert same('advance',b,s['next_offer'],(0,1,0),*args,**opts)[0]!='ok'
    assert same('advance',chain,replace(s['next_offer'],spent=('Z',)),(0,1,0),*args,**opts)[0]!='ok'
    assert same('replan',chain,*args,revised_minimum=F(0),**opts)[0]!='ok'
    assert not new._reusable_inputs((iter([1]),),{})
    assert new._reusable_inputs((1,[F(1)]),{'field_costs':{'A':F(1)}})
    print('five tampered/reordered/wrong-offer/empty-stage controls refused; one-shot fallback')


def workload(m):
    args=(4,);opts=dict(minimum_fraction=F(1),cost_cap=F(4));cert=certificate(args,opts)
    chain=m.open_chain(cert,*args,**opts);state=m.replay(chain,*args,**opts)
    for i in range(4):
        z=m.advance(chain,state['next_offer'],(0,1,0),*args,**opts);chain=z['chain'];state=z['state']
        if i<3:
            z=m.replan(chain,*args,revised_minimum=F(1),**opts);chain=z['chain'];state=z['state']
    assert state['status']=='SETTLED' and state['total_spent']==4 and state['remaining_depth']==0
    return chain,state


def bench():
    times=[[],[]];counts=[]
    for trial in range(3):
        for i,m in enumerate((old,new)):
            Hybrid.constructed=Hybrid.walks=Hybrid.leaves=0
            t=perf_counter();r=workload(m);times[i].append(perf_counter()-t)
            count=Hybrid.constructed,Hybrid.walks,Hybrid.leaves
            if trial==0:counts.append(count)
            if not i:expected=r
            else:assert r==expected
    print(f'four measurements / three replans whole controlled chain: constructors, walk nodes, leaf checks {counts[0]} -> {counts[1]}')
    print(f'3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s; exact final lineage/state parity')

if __name__=='__main__':court();adverse();bench()
