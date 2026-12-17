"""Test-only extension to exact A26 C API bridge for Horizon operations."""
import z3 as z


def install():
    substitute=z.bind('substitute',z.P,z.P,z.P,z.U,z.C.POINTER(z.P),z.C.POINTER(z.P))
    fresh=z.bind('mk_fresh_func_decl',z.P,z.P,z.S,z.U,z.C.POINTER(z.P),z.P)
    app=z.bind('mk_app',z.P,z.P,z.P,z.U,z.C.POINTER(z.P))
    def subst(expr,*pairs):
        return z.Expr(substitute(z.ctx,expr.ptr,len(pairs),z.arr([a for a,b in pairs]),z.arr([b for a,b in pairs])))
    def func(*sorts):
        domain=(z.P*(len(sorts)-1))(*sorts[:-1])
        decl=fresh(z.ctx,b'policy',len(sorts)-1,domain,sorts[-1])
        return lambda *args:z.Expr(app(z.ctx,decl,len(args),z.arr(args)))
    z.substitute=subst
    z.FreshFunction=func
    z.IntSort=lambda:z.ins
    z.BoolSort=lambda:z.bs
    z.BoolVal=z.to_expr
