from types import SimpleNamespace as N
from itertools import product
import pytest
from C128_PROFILE_COURSE_RECIPIENT import _project
from C129_FORWARD_PROFILE_STAFFING import _qualify
from mastra.families import Held

def test_projection_exhaustive():
    grants=('a','b'); schedules=(('A',),('B',),('A','B')); requirements=(('a',),('b',),('a','b'))
    tables={0:(('x',),('y',)),1:(('z',),)}; n=0
    # Independent full Boolean world enumeration; different staffability
    # for each table and each exact schedule, with partial grants.
    for left,right in product(product((None,False,True),repeat=2),repeat=2):
        cubes=tuple((j,tuple((k,v) for k,v in zip(grants,vals) if v is not None)) for j,vals in enumerate((left,right)))
        witnesses=tuple((j,items,s,tuple(k for k in req if k not in dict(items))) for j,items in cubes for s,req in zip(schedules,requirements) if all(dict(items).get(k) is not False for k in req))
        for bits in product((False,True),repeat=9):
            eligible=dict(zip(product((('x',),('y',),('z',)),schedules),bits))
            vals=[]
            for j,items in cubes:
                for t in tables[j]:
                    for b in product((False,True),repeat=2):
                        g=dict(zip(grants,b))
                        if any(g[k]!=v for k,v in items): continue
                        vals.append(any(eligible[t,s] and all(g[k] for k in req) for s,req in zip(schedules,requirements)))
            p=_project(N(witnesses=witnesses),cubes,tables,lambda t,s,p:eligible[t,s],('profile',),budget=20)
            assert p[:2]==(all(vals),any(vals))
            n+=1
    print('exact projection cases',n)

def test_historical_qualification_exhaustive():
    demand=N(activities=('work','care'),withdrawn=())
    states=list(product((False,True),repeat=3))
    n=0
    for a,b in product(states,repeat=2):
        def e(i,flags):return N(id=str(i),schedule=('work','care',str(i)),controllers=(),unresolved=('care',) if flags[0] else (),prior_unresolved=(('old','work'),) if flags[1] else (),access_contingent=flags[2],lifetime_burdens=(('worker',i+1),))
        es=(e(0,a),e(1,b)); tables=(('x',),('y',))
        for bits in product((False,True),repeat=4):
            ok=dict(zip(product(tables,('0','1')),bits))
            for recipe in ('MAPPED_RECIPE_COMPATIBLE','MAPPED_RECIPE_CONTRADICTED'):
                out=_qualify(es,tables,lambda t,s,p:ok[t,s[-1]],('profile',),demand,recipe,budget=4)
                known=all(any(ok[t,z.id] and not z.unresolved for z in es) for t in tables)
                possible=any(ok[t,z.id] for t in tables for z in es)
                qualified=recipe=='MAPPED_RECIPE_COMPATIBLE' and all(any(ok[t,z.id] and not(z.unresolved or z.prior_unresolved or z.access_contingent) for z in es) for t in tables)
                assert out[:3]==(known,possible,qualified)
                assert len(out[3])==sum(bits) and out[4]==4
                n+=1
    print('exact history cases',n)

def test_budget_refusals():
    with pytest.raises(Held):_project(N(witnesses=((0,(),('a',),()),)),((0,()),),{0:(('x',),('y',))},lambda *a:True,(),budget=1)
    e=N(id='a',schedule=('work',),controllers=(),unresolved=(),prior_unresolved=(),access_contingent=False,lifetime_burdens=())
    with pytest.raises(Held):_qualify((e,),(('x',),('y',)),lambda *a:True,(),N(activities=('work',),withdrawn=()),'MAPPED_RECIPE_COMPATIBLE',budget=1)
