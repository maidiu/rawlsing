"""C26 independent real libz3 SMT-LIB court, not incumbent Field execution."""
import ctypes as C
from ctypes.util import find_library
from C26_INTERPENETRATION import _fixture, plan


def solve(p, demands, withdrawn=()):
    # Generated finite integer stocks, known permissions, one period at a time.
    # This is an independent reference for this court only, not a product engine.
    lib=C.CDLL(find_library('z3'))
    for name,args,ret in [('Z3_mk_config',[],C.c_void_p),('Z3_del_config',[C.c_void_p],None),
        ('Z3_mk_context',[C.c_void_p],C.c_void_p),('Z3_del_context',[C.c_void_p],None),
        ('Z3_eval_smtlib2_string',[C.c_void_p,C.c_char_p],C.c_char_p)]:
        f=getattr(lib,name); f.argtypes=args; f.restype=ret
    names={a.key:f'a{i}' for i,a in enumerate(p.acts)}
    lines=[f'(declare-const {n} Bool)' for n in names.values()]
    def req(expr): lines.append(f'(assert {expr})')
    def add(xs): return '(+ '+' '.join(xs)+')' if len(xs)>1 else xs[0] if xs else '0'
    def term(a,m,k): return f'(ite {names[a.key]} {dict(getattr(a,m)).get(k,0)} 0)'
    balance={k:str(n) for k,n in p.stocks}
    for a in p.acts:
        x=names[a.key]
        if a.admitted is not True or set(a.veto)&set(withdrawn) and a.key not in p.committed:
            req(f'(not {x})')
        if a.key in p.committed or a.key in demands: req(x)
        for j in a.excludes: req(f'(not (and {x} {names[j]}))')
    for tick in sorted({a.at for a in p.acts}):
        now=[a for a in p.acts if a.at==tick]
        for a in now:
            for k,n in a.requires: req(f'(=> {names[a.key]} (>= {balance[k]} {n}))')
        for k,v in balance.items():
            spent=add([term(a,'uses',k) for a in now]); gained=add([term(a,'yields',k) for a in now])
            req(f'(>= {v} {spent})')
            balance[k]=f'(+ (- {v} {spent}) {gained})'
    lines.append('(check-sat)')
    cfg=lib.Z3_mk_config(); ctx=lib.Z3_mk_context(cfg);lib.Z3_del_config(cfg)
    try: return lib.Z3_eval_smtlib2_string(ctx,'\n'.join(lines).encode()).decode().strip()
    finally: lib.Z3_del_context(ctx)


if __name__=='__main__':
    a,b,c,admitted=_fixture()
    p=plan((a,b),c,admitted=admitted)
    cases=[(('shift',),(),'sat'),(('care',),(),'sat'),(('shift','care'),(),'unsat'),
           (('study',),(),'sat')]+[(('study',),(v,),'unsat') for v in ('provider','manager','director')]
    for demand,withdrawn,expected in cases:
        result=solve(p,demand,withdrawn)
        assert result==expected,(demand,withdrawn,result,expected)
        print(demand,withdrawn,result)
    print(f'{len(cases)} real libz3 checks; generated model only')
