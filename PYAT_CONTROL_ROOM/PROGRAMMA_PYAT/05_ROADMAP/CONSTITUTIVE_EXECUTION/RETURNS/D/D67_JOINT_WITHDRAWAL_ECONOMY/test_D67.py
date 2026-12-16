"""Detached generated field court: actual C101R reader, native libz3 via ctypes;
not actual C70/C94 source/authority or official z3 Python ABI integration."""
import ctypes as C, ctypes.util, sys, types, itertools, importlib.util, time, statistics
from dataclasses import dataclass, asdict, replace
from pathlib import Path
L=C.CDLL(ctypes.util.find_library('z3')); P=C.c_void_p; U=C.c_uint; I=C.c_int

def bind(name,ret,*args):
    f=getattr(L,'Z3_'+name);f.restype=ret;f.argtypes=args;return f
mk_config=bind('mk_config',P);mk_context=bind('mk_context',P,P);del_config=bind('del_config',None,P)
cfg=mk_config();ctx=mk_context(cfg);del_config(cfg)
mk_string_symbol=bind('mk_string_symbol',P,P,C.c_char_p);mk_bool_sort=bind('mk_bool_sort',P,P);mk_const=bind('mk_const',P,P,P,P);mk_not=bind('mk_not',P,P,P);mk_or=bind('mk_or',P,P,U,C.POINTER(P));mk_eq=bind('mk_eq',P,P,P,P);mk_true=bind('mk_true',P,P);mk_false=bind('mk_false',P,P)
mk_solver=bind('mk_solver',P,P);inc=bind('solver_inc_ref',None,P,P);dec=bind('solver_dec_ref',None,P,P);add=bind('solver_assert',None,P,P,P);check=bind('solver_check',I,P,P);getmodel=bind('solver_get_model',P,P,P);evalmodel=bind('model_eval',C.c_bool,P,P,P,C.c_bool,C.POINTER(P));boolval=bind('get_bool_value',I,P,P)
class Expr:
    def __init__(self,p):self.p=p
    def __ne__(self,b):return Expr(mk_not(ctx,mk_eq(ctx,self.p,(mk_true if b else mk_false)(ctx))))
def Bool(n):return Expr(mk_const(ctx,mk_string_symbol(ctx,n.encode()),mk_bool_sort(ctx)))
def Not(x):return Expr(mk_not(ctx,x.p))
def Or(*xs):return Expr(mk_or(ctx,len(xs),(P*len(xs))(*(x.p for x in xs))))
class Model:
    def __init__(self,p):self.p=p
    def eval(self,x,model_completion=True):
        a=P();assert evalmodel(ctx,self.p,x.p,model_completion,C.byref(a));return boolval(ctx,a)==1
class Solver:
    count=0;checks=0
    def __init__(self):self.p=mk_solver(ctx);inc(ctx,self.p);Solver.count+=1
    def __del__(self):dec(ctx,self.p)
    def set(self,**kw):pass # finite generated constraints only; no timeout equivalence claim
    def add(self,*xs):
        for x in xs:add(ctx,self.p,x.p)
    def check(self):Solver.checks+=1;return check(ctx,self.p)
    def model(self):return Model(getmodel(ctx,self.p))

def module(name,**kw):
    m=types.ModuleType(name);m.__dict__.update(kw);sys.modules[name]=m
class DiscoveryHold(Exception):pass
class Held(Exception):pass
@dataclass(frozen=True)
class Claim:
    key:str;bearer:str;alternatives:tuple
@dataclass(frozen=True)
class PositionIntent:
    terminal:object;claims:tuple;withdrawals:tuple;warrant:str='generated';derivation:str='derived'
module('z3',Solver=Solver,Not=Not,Or=Or,is_true=lambda x:x is True,sat=1,unsat=-1)
module('C67_MATERIAL_DISCOVERY',DiscoveryHold=DiscoveryHold,_nat=lambda x:type(x) is int and x>=0)
module('C73_RELATIONAL_POSITIONS',PositionIntent=PositionIntent,Claim=Claim)
module('C94_SITUATED_REPRODUCTION',verify=lambda *a,**k:None,dependencies=lambda x:(x,))
module('C70_CONSTITUTIVE_RECIPIENT',_root_fields=lambda terminal,admitted,limits:terminal)
module('mastra');module('mastra.families',Held=Held)

def load(n,path):
    spec=importlib.util.spec_from_file_location(n,Path(__file__).with_name(path));m=importlib.util.module_from_spec(spec);sys.modules[n]=m;spec.loader.exec_module(m);return m
base=load('preimage','preimage.py');cand=load('candidate','C101R_JOINT_DISTRIBUTION.py')
@dataclass
class Rule:
    parties:tuple;veto:tuple;uses:dict;yields:dict;burdens:dict
class Field:
    def __init__(self,n,scope):
        self.scope=(scope,);self.rules={f'r{i}':Rule(('person',), (f'c{i%4}',f'c{(i+1)%4}') if i%3==0 else (f'c{i%4}',), {'hours':i%2+1},{'goods':i%3+1},{'person':i%2}) for i in range(n)}
        self.choices={k:Bool(scope+k) for k in self.rules};self.committed={'r0'};self.unknown={'r3'};self.capacity_calls=0
        self.solver=types.SimpleNamespace(assertions=lambda:(self.choices['r0'],Or(Not(self.choices['r1']),Not(self.choices['r2']))))
        self.worlds=[frozenset(k for k,b in zip(self.rules,bits) if b) for bits in itertools.product((False,True),repeat=n) if bits[0] and not(bits[1] and bits[2])]
    def capacity(self,ds,withdrawn):
        self.capacity_calls+=1;w=set(withdrawn);worlds=[s for s in self.worlds if not any(w.intersection(self.rules[k].veto) for k in s-self.committed)]
        counts=[(sum(any(set(p)<=s for p in paths) for paths in ds.values()),not bool(s&self.unknown)) for s in worlds]
        return max((v for v,known in counts if known),default=None),max((v for v,_ in counts),default=None)

def run(m,i,ad,budget):
    Solver.count=Solver.checks=0;fields=[f for f,*_ in i.terminal[0]]
    for f in fields:f.capacity_calls=0
    start=time.perf_counter();r=m.read(i,admitted=ad,schedule_budget=budget);elapsed=time.perf_counter()-start
    # Only normalize returned values; field identity in the intent is unchanged.
    return (r.state,r.visited,tuple(asdict(c) for c in r.cases),r.selected,r.probability), (Solver.count,Solver.checks,sum(f.capacity_calls for f in fields),elapsed)

def make(n,withdrawals,fields=1):
    fs=[Field(n,f'f{x}') for x in range(fields)];terminal=(tuple((f,None,None,('source',j)) for j,f in enumerate(fs)),{'c0','c1','c2','c3'})
    i=PositionIntent(terminal,(Claim('a','person',(('r0','r1'),('r2',))),Claim('b','person',(('r3',),)),Claim('empty','person',())),withdrawals)
    return i,(i,'derived')

def main():
    # Every ordering and every budget through small field exhaustion.
    withdrawals=((),('c0',),('c1','c2'))
    courts=0
    for order in itertools.permutations(withdrawals):
        i,ad=make(5,order,2)
        expected,_=run(base,i,ad,4096)
        for budget in range(1,expected[1]+2):
            a,ma=run(base,i,ad,budget);b,mb=run(cand,i,ad,budget)
            assert a==b,(order,budget,a[:2],b[:2]);assert ma[2]==mb[2];courts+=1
    i,ad=make(11,((),('c0',),('c1',),('c2',),('c3',),('c0','c1'),('c2','c3')))
    times=[[],[]]
    for j in range(3):
        for idx,m in enumerate((base,cand)):
            r,metrics=run(m,i,ad,4096);times[idx].append(metrics[-1]);
            if idx==0:expected=r;old=metrics
            else:assert r==expected;new=metrics
    assert old[2]==new[2]==7
    print(f'{courts} differential budget/order courts passed; 3 workload parity trials; logical visited={r[1]}')
    print(f'enumeration solver instances {old[0]} -> {new[0]}; checks {old[1]} -> {new[1]}; owner capacity calls {old[2]} -> {new[2]}')
    print(f'wall medians (generated field/ctypes solver) {statistics.median(times[0]):.6f} -> {statistics.median(times[1]):.6f} s')
    try:cand.read(i,admitted=(i,));raise AssertionError('admission failure not raised')
    except DiscoveryHold:print('dependency revocation refused')
    # Ensure capacity remains live on restricted path and can contradict inference.
    f=i.terminal[0][0][0];real=f.capacity;f.capacity=lambda ds,withdrawn:(99,99) if withdrawn else real(ds,withdrawn)
    try:cand.read(i,admitted=ad);raise AssertionError('capacity failure not raised')
    except DiscoveryHold:print('withdrawn owner contradiction refused')
if __name__=='__main__':main()
