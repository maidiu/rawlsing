"""Narrow test-only C API bridge to installed libz3. Not a production binding."""
import ctypes as C
from ctypes.util import find_library

lib = C.CDLL(find_library('z3'))
P=C.c_void_p; U=C.c_uint; I=C.c_int; B=C.c_bool; S=C.c_char_p

def bind(name, restype, *argtypes):
    f=getattr(lib,'Z3_'+name); f.restype=restype; f.argtypes=argtypes; return f

mk_config=bind('mk_config',P); del_config=bind('del_config',None,P)
mk_context=bind('mk_context',P,P); cfg=mk_config(); ctx=mk_context(cfg); del_config(cfg)
mk_bool_sort=bind('mk_bool_sort',P,P); mk_int_sort=bind('mk_int_sort',P,P)
bs=mk_bool_sort(ctx); ins=mk_int_sort(ctx)
mk_symbol=bind('mk_string_symbol',P,P,S); mk_const=bind('mk_const',P,P,P,P)
mk_true=bind('mk_true',P,P); mk_false=bind('mk_false',P,P)
mk_int=bind('mk_int64',P,P,C.c_int64,P)
mk_not=bind('mk_not',P,P,P); mk_and=bind('mk_and',P,P,U,C.POINTER(P)); mk_or=bind('mk_or',P,P,U,C.POINTER(P))
mk_add=bind('mk_add',P,P,U,C.POINTER(P)); mk_sub=bind('mk_sub',P,P,U,C.POINTER(P)); mk_ite=bind('mk_ite',P,P,P,P,P)
mk_eq=bind('mk_eq',P,P,P,P); mk_ge=bind('mk_ge',P,P,P,P); mk_implies=bind('mk_implies',P,P,P,P)
get_bool=bind('get_bool_value',I,P,P); get_int=bind('get_numeral_int64',B,P,P,C.POINTER(C.c_int64))
mk_solver=bind('mk_solver',P,P); inc_solver=bind('solver_inc_ref',None,P,P); dec_solver=bind('solver_dec_ref',None,P,P)
solver_assert=bind('solver_assert',None,P,P,P); push=bind('solver_push',None,P,P); pop=bind('solver_pop',None,P,P,U)
check=bind('solver_check_assumptions',I,P,P,U,C.POINTER(P)); get_model=bind('solver_get_model',P,P,P)
model_inc=bind('model_inc_ref',None,P,P); model_dec=bind('model_dec_ref',None,P,P); model_eval=bind('model_eval',B,P,P,P,B,C.POINTER(P))
reason=bind('solver_get_reason_unknown',S,P,P); mk_params=bind('mk_params',P,P); params_inc=bind('params_inc_ref',None,P,P); params_dec=bind('params_dec_ref',None,P,P)
params_uint=bind('params_set_uint',None,P,P,P,U); solver_params=bind('solver_set_params',None,P,P,P)
version=bind('get_full_version',S)

def arr(values): return (P*len(values))(*(to_expr(x).ptr for x in values))

class Expr:
    def __init__(self,ptr):
        if not ptr: raise RuntimeError('null Z3 AST')
        self.ptr=ptr
    __hash__=object.__hash__
    def __bool__(self): raise TypeError('symbolic Boolean')
    def __eq__(self,other): return Expr(mk_eq(ctx,self.ptr,to_expr(other).ptr))
    def __ne__(self,other): return Not(self==other)
    def __ge__(self,other): return Expr(mk_ge(ctx,self.ptr,to_expr(other).ptr))
    def __le__(self,other): return to_expr(other)>=self
    def __add__(self,other): return Expr(mk_add(ctx,2,arr([self,other])))
    def __radd__(self,other): return self+other
    def __sub__(self,other): return Expr(mk_sub(ctx,2,arr([self,other])))
    def __rsub__(self,other): return Expr(mk_sub(ctx,2,arr([other,self])))
    def as_long(self):
        n=C.c_int64();
        if not get_int(ctx,self.ptr,C.byref(n)): raise ValueError('not int')
        return n.value

def to_expr(x):
    if isinstance(x,Expr): return x
    if type(x) is bool: return Expr((mk_true if x else mk_false)(ctx))
    if type(x) is int: return Expr(mk_int(ctx,x,ins))
    raise TypeError(type(x))

def Bool(name): return Expr(mk_const(ctx,mk_symbol(ctx,name.encode()),bs))
def Not(x): return Expr(mk_not(ctx,to_expr(x).ptr))
def _unpack(xs): return tuple(xs[0]) if len(xs)==1 and isinstance(xs[0],(list,tuple)) else xs
def And(*xs):
    xs=_unpack(xs); return Expr(mk_and(ctx,len(xs),arr(xs)))
def Or(*xs):
    xs=_unpack(xs); return Expr(mk_or(ctx,len(xs),arr(xs)))
def If(x,y,z): return Expr(mk_ite(ctx,to_expr(x).ptr,to_expr(y).ptr,to_expr(z).ptr))
def Implies(x,y): return Expr(mk_implies(ctx,to_expr(x).ptr,to_expr(y).ptr))
def AtLeast(*args): return to_expr(sum(If(x,1,0) for x in args[:-1]))>=args[-1]
def is_true(x): return get_bool(ctx,to_expr(x).ptr)==1
sat,unsat,unknown=1,-1,0

class Model:
    def __init__(self,ptr): self.ptr=ptr; model_inc(ctx,ptr)
    def __del__(self): model_dec(ctx,self.ptr)
    def eval(self,x,model_completion=False):
        value=P()
        if not model_eval(ctx,self.ptr,to_expr(x).ptr,model_completion,C.byref(value)): raise RuntimeError('model_eval failed')
        return Expr(value.value)

class Solver:
    def __init__(self):
        self.ptr=mk_solver(ctx); inc_solver(ctx,self.ptr); self._assert=[]; self._stack=[]
    def __del__(self): dec_solver(ctx,self.ptr)
    def set(self,timeout):
        p=mk_params(ctx); params_inc(ctx,p); params_uint(ctx,p,mk_symbol(ctx,b'timeout'),timeout); solver_params(ctx,self.ptr,p); params_dec(ctx,p)
    def add(self,*xs):
        for x in _unpack(xs):
            x=to_expr(x); solver_assert(ctx,self.ptr,x.ptr); self._assert.append(x)
    def assertions(self): return tuple(self._assert)
    def push(self): push(ctx,self.ptr); self._stack.append(len(self._assert))
    def pop(self): pop(ctx,self.ptr,1); self._assert=self._assert[:self._stack.pop()]
    def check(self,*xs):
        xs=_unpack(xs); return check(ctx,self.ptr,len(xs),arr(xs))
    def model(self): return Model(get_model(ctx,self.ptr))
    def reason_unknown(self): return reason(ctx,self.ptr).decode()

# Finite integer-law subset used by actual MASTRA participation.reach.
mk_fresh=bind('mk_fresh_const',P,P,S,P); mk_mul=bind('mk_mul',P,P,U,C.POINTER(P)); mk_gt=bind('mk_gt',P,P,P,P)
mk_real_sort=bind('mk_real_sort',P,P); rs=mk_real_sort(ctx)
def FreshBool(name): return Expr(mk_fresh(ctx,name.encode(),bs))
def FreshInt(name): return Expr(mk_fresh(ctx,name.encode(),ins))
def FreshReal(name): return Expr(mk_fresh(ctx,name.encode(),rs))
def IntVal(n): return to_expr(n)
def Real(name): return Expr(mk_const(ctx,mk_symbol(ctx,name.encode()),rs))
def Sum(*xs):
    xs=_unpack(xs)
    return Expr(mk_add(ctx,len(xs),arr(xs))) if xs else IntVal(0)
Expr.__mul__=lambda self,other: Expr(mk_mul(ctx,2,arr([self,other])))
Expr.__rmul__=Expr.__mul__
Expr.__gt__=lambda self,other: Expr(mk_gt(ctx,self.ptr,to_expr(other).ptr))
Expr.__lt__=lambda self,other: to_expr(other)>self

# D13: actual native Optimize for MASTRA integer conditional extrema.
# Test-only alternate binding; not production Python z3 compatibility.
mk_opt=bind('mk_optimize',P,P); opt_inc=bind('optimize_inc_ref',None,P,P); opt_dec=bind('optimize_dec_ref',None,P,P)
opt_assert=bind('optimize_assert',None,P,P,P); opt_push=bind('optimize_push',None,P,P); opt_pop=bind('optimize_pop',None,P,P)
opt_check=bind('optimize_check',I,P,P,U,C.POINTER(P)); opt_max=bind('optimize_maximize',U,P,P,P)
opt_upper=bind('optimize_get_upper',P,P,P,U); opt_model=bind('optimize_get_model',P,P,P)
opt_reason=bind('optimize_get_reason_unknown',S,P,P); opt_params=bind('optimize_set_params',None,P,P,P)
get_sort=bind('get_sort',P,P,P); get_sort_kind=bind('get_sort_kind',I,P,P)
get_num=bind('get_numerator',P,P,P); get_den=bind('get_denominator',P,P,P)
Expr.numerator_as_long=lambda self: Expr(get_num(ctx,self.ptr)).as_long()
Expr.denominator_as_long=lambda self: Expr(get_den(ctx,self.ptr)).as_long()
def is_int_value(x):
    x=to_expr(x)
    return get_sort_kind(ctx,get_sort(ctx,x.ptr))==2 and bool(get_int(ctx,x.ptr,C.byref(C.c_int64())))
class _Handle:
    def __init__(self,opt,index): self.opt,self.index=opt,index
    def upper(self): return Expr(opt_upper(ctx,self.opt.ptr,self.index))
class Optimize:
    def __init__(self): self.ptr=mk_opt(ctx); opt_inc(ctx,self.ptr)
    def __del__(self): opt_dec(ctx,self.ptr)
    def set(self,timeout):
        p=mk_params(ctx); params_inc(ctx,p); params_uint(ctx,p,mk_symbol(ctx,b'timeout'),timeout); opt_params(ctx,self.ptr,p); params_dec(ctx,p)
    def add(self,*xs):
        for x in _unpack(xs): opt_assert(ctx,self.ptr,to_expr(x).ptr)
    def push(self): opt_push(ctx,self.ptr)
    def pop(self): opt_pop(ctx,self.ptr)
    def maximize(self,x): return _Handle(self,opt_max(ctx,self.ptr,to_expr(x).ptr))
    def check(self,*xs):
        xs=_unpack(xs); return opt_check(ctx,self.ptr,len(xs),arr(xs))
    def model(self): return Model(opt_model(ctx,self.ptr))
    def reason_unknown(self): return opt_reason(ctx,self.ptr).decode()

# B37: additional exact C-API operations exercised by the incumbent test suite.
# Deliberately not a complete z3py replacement; unsupported constructs fail.
from fractions import Fraction as _Fraction
mk_numeral=bind('mk_numeral',P,P,S,P)
get_numeral_string=bind('get_numeral_string',S,P,P)
is_eq_ast=bind('is_eq_ast',B,P,P,P)
mk_unary_minus=bind('mk_unary_minus',P,P,P)
mk_distinct=bind('mk_distinct',P,P,U,C.POINTER(P))
mk_fresh_func_decl=bind('mk_fresh_func_decl',P,P,S,U,C.POINTER(P),P)
mk_app=bind('mk_app',P,P,P,U,C.POINTER(P))
to_app=bind('to_app',P,P,P)
mk_exists_const=bind('mk_exists_const',P,P,U,U,C.POINTER(P),U,C.POINTER(P),P)
substitute_ast=bind('substitute',P,P,P,U,C.POINTER(P),C.POINTER(P))
simplify_ast=bind('simplify',P,P,P)
opt_min=bind('optimize_minimize',U,P,P,P)
opt_lower=bind('optimize_get_lower',P,P,P,U)

def RealVal(x):
    if type(x) not in (int,_Fraction,str): raise TypeError('exact rational required')
    return Expr(mk_numeral(ctx,str(x).encode(),rs))
_old_to_expr=to_expr
def to_expr(x):
    return RealVal(x) if type(x) is _Fraction else _old_to_expr(x)
def BoolVal(x):
    if type(x) is not bool: raise TypeError('Boolean required')
    return to_expr(x)
def Int(name): return Expr(mk_const(ctx,mk_symbol(ctx,name.encode()),ins))
def IntSort(): return ins
def BoolSort(): return bs
def Distinct(*xs):
    xs=_unpack(xs);return Expr(mk_distinct(ctx,len(xs),arr(xs)))
def eq(a,b): return is_eq_ast(ctx,to_expr(a).ptr,to_expr(b).ptr)
def simplify(x): return Expr(simplify_ast(ctx,to_expr(x).ptr))
def substitute(x,*pairs):
    if len(pairs)==1 and isinstance(pairs[0],list): pairs=tuple(pairs[0])
    return Expr(substitute_ast(ctx,to_expr(x).ptr,len(pairs),arr([a for a,b in pairs]),arr([b for a,b in pairs])))
def Exists(xs,body):
    xs=tuple(xs)
    return Expr(mk_exists_const(ctx,0,len(xs),(P*len(xs))(*(to_app(ctx,to_expr(x).ptr) for x in xs)),0,(P*0)(),to_expr(body).ptr))
def FreshFunction(*sorts):
    if not sorts: raise ValueError('function range required')
    decl=mk_fresh_func_decl(ctx,b'function',len(sorts)-1,(P*(len(sorts)-1))(*sorts[:-1]),sorts[-1])
    def invoke(*xs):
        if len(xs)!=len(sorts)-1: raise ValueError('function arity')
        return Expr(mk_app(ctx,decl,len(xs),arr(xs)))
    return invoke
Expr.__neg__=lambda self:Expr(mk_unary_minus(ctx,self.ptr))
Expr.as_long=lambda self:int(get_numeral_string(ctx,self.ptr).decode())
_Handle.lower=lambda self:Expr(opt_lower(ctx,self.opt.ptr,self.index))
Optimize.minimize=lambda self,x:_Handle(self,opt_min(ctx,self.ptr,to_expr(x).ptr))
