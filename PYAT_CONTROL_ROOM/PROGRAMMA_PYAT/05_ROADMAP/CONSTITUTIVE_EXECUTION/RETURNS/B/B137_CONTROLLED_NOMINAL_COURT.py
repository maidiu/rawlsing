"""Exact fixture grammar and independent complete-data oracle; NOT Study."""
from collections import Counter
from itertools import combinations,product
import pytest
from B08_ECONOMY_FIXTURE import _generated_values
from test_B137_NOMINAL_SCIENTIFIC_CIRCUIT import NAMES,SOURCE,TARGET,rows

@pytest.mark.parametrize('mode,d',[('source',SOURCE),('training',TARGET),('validation',TARGET)])
def test_all_proper_faces_and_exact_physical_grammar(mode,d):
    raw=rows(d,mode);values,declared=_generated_values(NAMES,False,raw,d)
    assert len(values)==36 and declared==d
    assert values==[list(r)+['A'] for r in raw]
    for pair in combinations(('X','Y','P'),2):
        ix=[NAMES.index(a) for a in pair]
        count=Counter(tuple(r[i] for i in ix) for r in raw)
        assert set(count)==set(product(*(d[a] for a in pair)))
        assert set(count.values())=={4}
    # The proper faces remain identical within either recognition context.
    for w in d['W']:
        for pair in combinations(('X','Y','P'),2):
            ix=[NAMES.index(a) for a in pair]
            count=Counter(tuple(r[i] for i in ix) for r in raw if r[1]==w)
            assert len(count)==9 and set(count.values())=={2}

def test_contextual_discrimination_independent_oracle():
    # Explicit nominal relation lookup, independent of row generator algebra.
    comp=((0,1,2),(1,2,0),(2,0,1))
    counter=((0,2,1),(1,0,2),(2,1,0))
    expected={'source':((18,18),(6,6)),
              'training':((6,6),(18,18)),
              'validation':((0,6),(6,18))}
    for mode,d in [('source',SOURCE),('training',TARGET),('validation',TARGET)]:
        out=[]
        for law in (comp,counter):
            counts=[]
            for w in d['W']:
                cases=[r for r in rows(d,mode) if r[1]==w]
                assert len(cases)==18
                counts.append(sum(r[4]==d['P'][law[d['X'].index(r[0])][d['Y'].index(r[2])]]
                                  for r in cases))
            out.append(tuple(counts))
        assert tuple(out)==expected[mode]

def test_binary_preserved_and_nominal_invalid_refused():
    binary=tuple(product(range(2),repeat=len(NAMES)))
    actual,domains=_generated_values(NAMES,False,binary,None)
    assert actual==[list(map(str,r))+['A'] for r in binary]
    assert domains=={a:('0','1') for a in NAMES}
    data=rows(SOURCE,'source')
    for bad in ({**SOURCE,'P':('family-use','family-use')},
                {**SOURCE,'P':('family-use','shared-use')},
                {**SOURCE,'P':('family-use','shared-use','public-use','unrealized')},
                {**SOURCE,'P':('family-use',2)},
                {a:d for a,d in SOURCE.items() if a!='P'}):
        with pytest.raises(ValueError):_generated_values(NAMES,False,data,bad)
    with pytest.raises(ValueError):_generated_values(NAMES,'OPPOSED',data,SOURCE)
    with pytest.raises(ValueError):_generated_values(NAMES,False,((0,)*len(NAMES),),SOURCE)
