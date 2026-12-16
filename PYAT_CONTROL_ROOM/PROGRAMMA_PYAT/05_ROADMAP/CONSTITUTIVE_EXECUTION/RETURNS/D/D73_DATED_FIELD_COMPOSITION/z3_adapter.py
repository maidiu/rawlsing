"""Test-only native libz3 C adapter, not the official Python API."""
import ctypes as C, ctypes.util
L=C.CDLL(ctypes.util.find_library('z3')); P=C.c_void_p; U=C.c_uint; I=C.c_int

def bind(name,ret,*args):
    f=getattr(L,'Z3_'+name);f.restype=ret;f.argtypes=args;return f
mk_config=bind('mk_config',P);mk_context=bind('mk_context',P,P);del_config=bind('del_config',None,P)
cfg=mk_config();ctx=mk_context(cfg);del_config(cfg)
mk_string_symbol=bind('mk_string_symbol',P,P,C.c_char_p);mk_bool_sort=bind('mk_bool_sort',P,P);mk_int_sort=bind('mk_int_sort',P,P);mk_const=bind('mk_const',P,P,P,P);mk_int=bind('mk_int',P,P,I,P);mk_not=bind('mk_not',P,P,P);mk_or=bind('mk_or',P,P,U,C.POINTER(P));mk_and=bind('mk_and',P,P,U,C.POINTER(P));mk_add=bind('mk_add',P,P,U,C.POINTER(P));mk_eq=bind('mk_eq',P,P,P,P);mk_ite=bind('mk_ite',P,P,P,P,P);mk_true=bind('mk_true',P,P);mk_false=bind('mk_false',P,P)
mk_sub=bind('mk_sub',P,P,U,C.POINTER(P));mk_mul=bind('mk_mul',P,P,U,C.POINTER(P));mk_ge=bind('mk_ge',P,P,P,P);mk_gt=bind('mk_gt',P,P,P,P);mk_ast_to_string=bind('ast_to_string',C.c_char_p,P,P);get_int=bind('get_numeral_int64',C.c_bool,P,P,C.POINTER(C.c_int64))
mk_le=bind('mk_le',P,P,P,P);mk_implies=bind('mk_implies',P,P,P,P)
mk_solver=bind('mk_solver',P,P);inc=bind('solver_inc_ref',None,P,P);dec=bind('solver_dec_ref',None,P,P);add=bind('solver_assert',None,P,P,P);check=bind('solver_check_assumptions',I,P,P,U,C.POINTER(P));getmodel=bind('solver_get_model',P,P,P);evalmodel=bind('model_eval',C.c_bool,P,P,P,C.c_bool,C.POINTER(P));boolval=bind('get_bool_value',I,P,P)
class Expr:
    def __init__(self,p):self.p=p
    def __eq__(self,b):return Expr(mk_eq(ctx,self.p,coerce(b).p))
    def __ne__(self,b):return Not(self==b)
    def __le__(self,b):return Expr(mk_le(ctx,self.p,coerce(b).p))
    def __ge__(self,b):return Expr(mk_ge(ctx,self.p,coerce(b).p))
    def __gt__(self,b):return Expr(mk_gt(ctx,self.p,coerce(b).p))
    def __add__(self,b):return Sum((self,b))
    def __radd__(self,b):return Sum((b,self))
    def __sub__(self,b):return Expr(mk_sub(ctx,2,arr((self,b))))
    def __rsub__(self,b):return Expr(mk_sub(ctx,2,arr((b,self))))
    def __mul__(self,b):return Expr(mk_mul(ctx,2,arr((self,b))))
    def __rmul__(self,b):return Expr(mk_mul(ctx,2,arr((b,self))))
    def __str__(self):return mk_ast_to_string(ctx,self.p).decode()
    def as_long(self):
        v=C.c_int64();assert get_int(ctx,self.p,C.byref(v));return v.value
def coerce(x):
    if type(x) is bool:return Expr((mk_true if x else mk_false)(ctx))
    if type(x) is int:return Expr(mk_int(ctx,x,mk_int_sort(ctx)))
    assert type(x) is Expr;return x
_counter=0
def Bool(n):return Expr(mk_const(ctx,mk_string_symbol(ctx,n.encode()),mk_bool_sort(ctx)))
def IntVal(n):return coerce(n)
def FreshInt(n):
    global _counter
    _counter+=1;return Expr(mk_const(ctx,mk_string_symbol(ctx,f'{n}_{_counter}'.encode()),mk_int_sort(ctx)))
def FreshBool(n):
    global _counter
    _counter+=1;return Expr(mk_const(ctx,mk_string_symbol(ctx,f'{n}_{_counter}'.encode()),mk_bool_sort(ctx)))
def Implies(a,b):return Expr(mk_implies(ctx,coerce(a).p,coerce(b).p))
def Not(x):return Expr(mk_not(ctx,coerce(x).p))
def arr(xs):return (P*len(xs))(*(coerce(x).p for x in xs))
def Or(*xs):return Expr(mk_or(ctx,len(xs),arr(xs)))
def And(*xs):return Expr(mk_and(ctx,len(xs),arr(xs)))
def Sum(xs):
    xs=tuple(xs);return Expr(mk_add(ctx,len(xs),arr(xs))) if xs else IntVal(0)
def AtLeast(*xs):return Sum(If(x,1,0) for x in xs[:-1])>=xs[-1]
def If(a,b,c):return Expr(mk_ite(ctx,coerce(a).p,coerce(b).p,coerce(c).p))
def is_true(x):return x is True
sat=1;unsat=-1;unknown=0
class Model:
    def __init__(self,p):self.p=p
    def eval(self,x,model_completion=True):
        a=P();assert evalmodel(ctx,self.p,x.p,model_completion,C.byref(a));v=boolval(ctx,a);return v==1 if v else Expr(a)
class Solver:
    count=checks=0
    def __init__(self):self.p=mk_solver(ctx);inc(ctx,self.p);self._assertions=[];Solver.count+=1
    def __del__(self):dec(ctx,self.p)
    def set(self,**kw):pass # finite test only; no official timeout equivalence
    def add(self,*xs):
        for x in xs:add(ctx,self.p,coerce(x).p);self._assertions.append(x)
    def assertions(self):return tuple(self._assertions)
    def check(self,*xs):Solver.checks+=1;return check(ctx,self.p,len(xs),arr(xs))
    def model(self):return Model(getmodel(ctx,self.p))
    def reason_unknown(self):return 'native test adapter unknown'
