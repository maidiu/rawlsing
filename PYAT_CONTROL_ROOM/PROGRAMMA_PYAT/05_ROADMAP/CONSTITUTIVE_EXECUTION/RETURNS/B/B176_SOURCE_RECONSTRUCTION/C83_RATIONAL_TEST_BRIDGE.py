"""Test-only real numeral operations over incumbent A26/C31 libz3 bridge.
No replacement LP, policy or production solver; use official z3py when present.
"""
from fractions import Fraction
import z3 as z


def install():
    if hasattr(z,'RealVal'):return
    from C31_HORIZON_TEST_BRIDGE import install as horizon
    horizon()
    real=z.bind('mk_numeral',z.P,z.P,z.S,z.P)
    numeral=z.bind('get_numeral_string',z.S,z.P,z.P)
    sort=z.bind('get_sort',z.P,z.P,z.P)
    sort_kind=z.bind('get_sort_kind',z.I,z.P,z.P)
    int2real=z.bind('mk_int2real',z.P,z.P,z.P)
    simplify=z.bind('simplify',z.P,z.P,z.P)
    unary=z.bind('mk_unary_minus',z.P,z.P,z.P)
    def rval(n):
        n=Fraction(n)
        return z.Expr(real(z.ctx,str(n).encode(),z.rs))
    def kind(x):return sort_kind(z.ctx,sort(z.ctx,x.ptr))
    old=z.to_expr
    def expr(x):return rval(x) if type(x) is Fraction else old(x)
    z.to_expr=expr
    def coerce(*xs):
        a=tuple(map(expr,xs))
        if any(kind(x)==3 for x in a):
            a=tuple(z.Expr(int2real(z.ctx,x.ptr)) if kind(x)==2 else x for x in a)
        return a
    def binary(op,arr=False):
        def f(self,other):
            a,b=coerce(self,other)
            return z.Expr(op(z.ctx,2,z.arr((a,b))) if arr else op(z.ctx,a.ptr,b.ptr))
        return f
    z.Expr.__add__=binary(z.mk_add,True);z.Expr.__radd__=z.Expr.__add__
    z.Expr.__sub__=binary(z.mk_sub,True);z.Expr.__rsub__=lambda self,other:expr(other)-self
    z.Expr.__mul__=binary(z.mk_mul,True);z.Expr.__rmul__=z.Expr.__mul__
    z.Expr.__eq__=binary(z.mk_eq);z.Expr.__ne__=lambda self,other:z.Not(self==other)
    z.Expr.__ge__=binary(z.mk_ge);z.Expr.__le__=lambda self,other:expr(other)>=self
    z.Expr.__gt__=binary(z.mk_gt);z.Expr.__lt__=lambda self,other:expr(other)>self
    z.Expr.__neg__=lambda self:z.Expr(unary(z.ctx,self.ptr))
    def cond(x,y,n):
        a,b=coerce(y,n);return z.Expr(z.mk_ite(z.ctx,expr(x).ptr,a.ptr,b.ptr))
    def total(*xs):
        a=coerce(*z._unpack(xs))
        return z.Expr(z.mk_add(z.ctx,len(a),z.arr(a))) if a else z.IntVal(0)
    z.If=cond;z.Sum=total
    z.RealVal=rval;z.simplify=lambda x:z.Expr(simplify(z.ctx,expr(x).ptr))
    z.is_int_value=lambda x:kind(x)==2
    def value(x):return Fraction(numeral(z.ctx,x.ptr).decode())
    z.Expr.numerator_as_long=lambda x:value(x).numerator
    z.Expr.denominator_as_long=lambda x:value(x).denominator
