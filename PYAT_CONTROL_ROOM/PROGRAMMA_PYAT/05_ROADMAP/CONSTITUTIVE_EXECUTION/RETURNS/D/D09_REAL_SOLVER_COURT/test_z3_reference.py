"""Separate finite integer-law court using actual system libz3, not MASTRA identify."""
from ctypes import CDLL,c_void_p,c_char_p,c_uint,byref
from ctypes.util import find_library
from itertools import product
from time import perf_counter
from test_covered_family import batch,tables_for,canonical,project,Inconsistent


def solve_families(axes,n,families):
    z=CDLL(find_library('z3'))
    for name,args,result in [('Z3_mk_config',[],c_void_p),('Z3_mk_context',[c_void_p],c_void_p),
                             ('Z3_del_config',[c_void_p],None),('Z3_del_context',[c_void_p],None),
                             ('Z3_eval_smtlib2_string',[c_void_p,c_char_p],c_char_p),
                             ('Z3_get_version',[c_void_p]*4,None)]:
        f=getattr(z,name);f.argtypes=args;f.restype=result
    v=[c_uint() for _ in range(4)];z.Z3_get_version(*[byref(x) for x in v])
    cells=tuple(product('01',repeat=len(axes)));var={c:f'n{i}' for i,c in enumerate(cells)}
    plus=lambda names:'(+ '+' '.join(names)+')' if len(names)>1 else names[0]
    script=['(set-option :timeout 10000)']
    for name in var.values():script.extend([f'(declare-const {name} Int)',f'(assert (>= {name} 0))'])
    script.append(f'(assert (= {plus(list(var.values()))} {n}))')
    for family in families:
        script.append('(push)')
        for scope,rows in family:
            ix=tuple(axes.index(a) for a in scope)
            for row in product('01',repeat=len(scope)):
                names=[var[c] for c in cells if tuple(c[i] for i in ix)==row]
                script.append(f'(assert (= {plus(names)} {rows.get(row,0)}))')
        script.extend(['(check-sat)','(pop)'])
    cfg=z.Z3_mk_config();ctx=z.Z3_mk_context(cfg);z.Z3_del_config(cfg)
    start=perf_counter()
    try:answers=z.Z3_eval_smtlib2_string(ctx,'\n'.join(script).encode()).decode().splitlines()
    finally:z.Z3_del_context(ctx)
    assert len(answers)==len(families) and set(answers)<= {'sat','unsat'},answers[:10]
    print('actual libz3',tuple(x.value for x in v),'families',len(answers),'sat',answers.count('sat'),'seconds',perf_counter()-start)
    return tuple(x=='sat' for x in answers)


def court(batch,axes,n,scopes,covered):
    domains=dict.fromkeys(axes,('0','1'))
    families=tuple(tuple(zip(scopes,rows)) for rows in product(*(tuple(tables_for(scope,n)) for scope in scopes)))
    possible={tuple(canonical(project(l,axes,scope)) for scope in scopes) for l in tables_for(axes,n)}
    actual=solve_families(axes,n,families)
    for fam,sat in zip(families,actual):
        assert sat==(tuple(canonical(rows) for _,rows in fam) in possible)
        tables={(f's{i}',scope):rows for i,(scope,rows) in enumerate(fam)}
        try:got=batch._covered_family(domains,tables)
        except Inconsistent:got='inconsistent'
        if covered:assert got is True if sat else got=='inconsistent'
        else:assert got is False  # cyclic missing fill never certifies, even when feasible


def test_actual_z3_acyclic_pairs(batch):
    court(batch,tuple('abc'),3,(tuple('ab'),tuple('bc')),True)


def test_actual_z3_uncovered_cycles(batch):
    court(batch,tuple('abc'),2,(tuple('ab'),tuple('bc'),tuple('ac')),False)


def test_actual_z3_overlapping_triples(batch):
    court(batch,tuple('abcd'),2,(tuple('abc'),tuple('bcd')),True)
