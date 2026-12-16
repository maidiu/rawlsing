"""C119 contradiction workload; actual Field.capacity excerpt and alternate libz3."""
from dataclasses import dataclass
from types import SimpleNamespace as N, ModuleType
from itertools import combinations, product
from pathlib import Path
from random import Random
from ctypes import CDLL,c_void_p,c_char_p
from time import perf_counter
from statistics import median
import sys

class Held(Exception):pass
class Hold(Exception):pass

def require(ok,msg):
    if not ok:raise Hold(msg)
def integer(v):return type(v) is int and v>=0

@dataclass(frozen=True)
class Episode:
    scope:tuple
    claims:tuple
    attained:tuple

class Expr:
    @staticmethod
    def And(*x):return ('and',x)
    @staticmethod
    def Or(*x):return ('or',x)
    @staticmethod
    def Not(x):return ('not',(x,))
    @staticmethod
    def AtLeast(*x):return ('atleast',x)
z=Expr()

def eval_expr(x,chosen):
    op,args=x
    if op=='var':return args in chosen
    if op=='and':return all(eval_expr(y,chosen) for y in args)
    if op=='or':return any(eval_expr(y,chosen) for y in args)
    if op=='not':return not eval_expr(args[0],chosen)
    if op=='atleast':return sum(eval_expr(y,chosen) for y in args[:-1])>=args[-1]
    raise AssertionError(op)

def smt(x):
    op,args=x
    if op=='var':return args
    if op=='atleast':return '((_ at-least '+str(args[-1])+') '+' '.join(map(smt,args[:-1]))+')'
    return '('+op+' '+' '.join(map(smt,args))+')'

# Exact owner method, controlled constructor and SMT expression adapter.
ns={'z':z}
exec('class Owner:\n'+Path(__file__).with_name('capacity.py').read_text(),ns)
owner_capacity=ns['Owner'].capacity

class Field:
    def __init__(self,rules,unknown,committed,models,*,native=False,holds=(),transient=False):
        self.scope=('generated','field');self.rules={k:N(veto=v) for k,v in rules.items()}
        self.unknown=set(unknown);self.committed=set(committed);self.models=tuple(models)
        self.choices={k:('var',k) for k in rules};self.calls=0;self.checks=0
        self.native=Native(rules,models) if native else None
        self.holds=set(map(frozenset,holds));self.transient=transient;self.failed=set()
    def capacity(self,demands,*,withdrawn=()):
        self.calls+=1
        block=frozenset(k for k,a in self.rules.items() if k not in self.committed and set(a.veto)&set(withdrawn))
        if block in self.holds and (not self.transient or block not in self.failed):
            self.failed.add(block);raise Held('controlled owner hold')
        return owner_capacity(self,demands,withdrawn=withdrawn)
    def _sat(self,*xs):
        self.checks+=1
        if self.native:return self.native.check(xs)
        return any(all(eval_expr(x,m) for x in xs) for m in self.models)
    def close(self):
        if self.native:self.native.close()

class Foreign(Field):pass

m=ModuleType('mastra.families');m.Held=Held;sys.modules[m.__name__]=m
m=ModuleType('mastra.field');m.Field=Field;sys.modules[m.__name__]=m

def load(n):
    ns=dict(require=require,integer=integer,Episode=Episode,combinations=combinations)
    exec(Path(__file__).with_name(n+'.py').read_text(),ns);return ns['contradictions']
old,new=load('pre'),load('post')

class Native:
    lib=CDLL('libz3.so.4')
    lib.Z3_mk_config.restype=c_void_p;lib.Z3_mk_context.argtypes=[c_void_p];lib.Z3_mk_context.restype=c_void_p
    lib.Z3_del_config.argtypes=[c_void_p];lib.Z3_del_context.argtypes=[c_void_p]
    lib.Z3_eval_smtlib2_string.argtypes=[c_void_p,c_char_p];lib.Z3_eval_smtlib2_string.restype=c_char_p
    def __init__(self,rules,models):
        cfg=self.lib.Z3_mk_config();self.ctx=self.lib.Z3_mk_context(cfg);self.lib.Z3_del_config(cfg)
        decl=' '.join(f'(declare-const {k} Bool)' for k in rules)
        worlds=' '.join('(and '+' '.join(k if k in m else f'(not {k})' for k in rules)+')' for m in models)
        self.eval(decl+' (assert '+('(or '+worlds+')' if worlds else 'false')+')')
    def eval(self,s):return self.lib.Z3_eval_smtlib2_string(self.ctx,s.encode()).decode().strip()
    def check(self,xs):
        ans=self.eval('(push) '+' '.join('(assert '+smt(x)+')' for x in xs)+' (check-sat) (pop)')
        if ans=='unknown':raise Held('native unknown')
        assert ans in ('sat','unsat'),ans
        return ans=='sat'
    def close(self):self.lib.Z3_del_context(self.ctx)


def oracle(f,claims,withdrawn=()):
    revoked={k for k,a in f.rules.items() if k not in f.committed and set(a.veto)&set(withdrawn)}
    def max_reached(blocked):
        return max((sum(any(set(path)<=m for path in paths) for paths in claims.values())
                    for m in f.models if not m&blocked),default=None)
    return max_reached(revoked|f.unknown),max_reached(revoked)


def fixture(seed):
    rng=Random(seed);n=rng.randint(1,6);ks=tuple('x'+str(i) for i in range(n));cs=tuple('c'+str(i) for i in range(5))
    # Some intentionally overlapping physical controls, plus distinct controls.
    rules={k:tuple(c for c in cs if rng.randrange(3)==0) for k in ks}
    if seed%3==0:rules={k:tuple(cs[:4]) if i%2 else tuple(cs) for i,k in enumerate(ks)}
    unknown={k for k in ks if rng.randrange(4)==0};committed={k for k in ks if rng.randrange(8)==0}
    unknown-=committed
    models=tuple(frozenset(k for k,b in zip(ks,bits) if b) for bits in product((False,True),repeat=n)
                 if rng.randrange(3) and all(bits[ks.index(k)] for k in committed))
    claims=tuple((f'need{i}','bearer',tuple(tuple(sorted(rng.sample(ks,rng.randint(1,min(3,n))))) for _ in range(rng.randrange(4)))) for i in range(1+seed%5))
    # Each episode retains its own actual/unmet status, even across equivalent cuts.
    attained=tuple(k for k,_,paths in claims if any(set(p)<= (models[0] if models else set()) for p in paths))
    return (rules,unknown,committed,models),Episode(('generated','field'),claims,attained)


def verify_result(out,ep,f):
    claims={k:p for k,b,p in ep.claims if p}
    assert out['baseline']==(oracle(f,claims) if claims else (0,0))
    for cut in out['controller_withdrawals']:
        if cut['capacity'] is not None:
            assert cut['capacity']==(oracle(f,claims,cut['withdrawn']) if claims else (0,0))
        for k in cut['assessed_needs']:
            possible=oracle(f,{k:claims[k]})[1]==1
            lost=oracle(f,{k:claims[k]},cut['withdrawn'])[1]==0
            # Unassessed pre-withdrawal singleton can prevent a loss claim.
            if k in cut['lost_possible_needs']:assert possible and lost
    for ks in out['minimum_conflicts']:
        assert oracle(f,{k:claims[k] for k in ks})[1]<len(ks)
        for subset in combinations(ks,len(ks)-1):
            if subset:assert oracle(f,{k:claims[k] for k in subset})[1]==len(subset)


def court():
    n=0
    for seed in range(180):
        data,ep=fixture(seed)
        for budget in (1,2,8,17,64,512):
            a=Field(*data);b=Field(*data)
            x=old(ep,a,budget=budget);y=new(ep,b,budget=budget)
            assert x==y,(seed,budget,x,y)
            verify_result(y,ep,b);n+=1
    print(f'{n} exact full contradiction reports, logical caps and independent capacity/conflict oracles')
    # Equivalent control blocks are NOT merged in the output. Known holds
    # stay unknown and do not get cached as a zero or successful result.
    data,ep=fixture(0);rules={'x0':('a','b','c'),'x1':('d',),'x2':('a','b','c')}
    data=(rules,{'x0'},{'x2'},(frozenset({'x2'}),frozenset({'x0','x2'}),frozenset({'x1','x2'})))
    ep=Episode(('generated','field'),(('n','w',(('x0',),)),('p','w',(('x1',),)),('u','w',())),())
    for budget in (8,64,512):
        a=Field(*data,holds=({'x0'},));b=Field(*data,holds=({'x0'},))
        assert old(ep,a,budget=budget)==new(ep,b,budget=budget)
    f=Field(*data,holds=({'x0'},),transient=True);out=new(ep,f,budget=512)
    assert out['owner_holds'] and any(x['withdrawn']==('b',) and x['capacity'] is not None for x in out['controller_withdrawals'])
    a=Foreign(*data);b=Foreign(*data);assert old(ep,a,budget=512)==new(ep,b,budget=512) and a.calls==b.calls
    for bad,budget in ((ep,0),(ep,513),(Episode(('wrong',),ep.claims,()),64)):
        for fn in (old,new):
            try:fn(bad,Field(*data),budget=budget)
            except Hold:pass
            else:raise AssertionError('invalid scope/budget accepted')
    print('three persistent-hold budget comparisons, transient-hold retry, foreign-owner fallback, six invalid scope/budget refusals')


def bench():
    ks=tuple('x'+str(i) for i in range(6));cs=tuple('c%02d'%i for i in range(12))
    rules={k:cs if i<3 else () for i,k in enumerate(ks)}
    models=tuple(frozenset(k for k,b in zip(ks,bits) if b) for bits in product((False,True),repeat=len(ks)) if sum(bits)<=2)
    data=(rules,{'x1'},set(),models)
    ep=Episode(('generated','field'),tuple(('n'+str(i),'w',((k,),)) for i,k in enumerate(ks)),())
    times=[[],[]];counts=[]
    for trial in range(3):
        for i,fn in enumerate((old,new)):
            f=Field(*data,native=True);t=perf_counter()
            try:
                out=fn(ep,f,budget=512);times[i].append(perf_counter()-t)
                verify_result(out,ep,f);count=(f.calls,f.checks)
            finally:f.close()
            if trial==0:counts.append(count)
            if i==0:expected=out
            else:assert out==expected
    print(f'actual libz3 contradiction workload: {out["visited"]} logical inquiries, {len(out["controller_withdrawals"])} distinct coalition rows; capacity calls/solver checks {counts[0]} -> {counts[1]}; median {median(times[0]):.6f} -> {median(times[1]):.6f}s')

if __name__=='__main__':court();bench()
