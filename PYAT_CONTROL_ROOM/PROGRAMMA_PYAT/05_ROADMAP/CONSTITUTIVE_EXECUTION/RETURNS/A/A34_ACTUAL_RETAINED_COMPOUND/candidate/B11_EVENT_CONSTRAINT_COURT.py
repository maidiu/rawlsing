"""Generated actual I03 -> Q018/Q020 source replay -> bounded event batch.
Independent rational finite-lattice oracle; no original or issuer authority.
"""
from fractions import Fraction as F
from itertools import combinations, product
from unittest.mock import patch
import pytest
from rawlsing_next import pre553_s04_partially_identified_repertoire as p
from rawlsing_next import pre553_s04_uncertain_repertoire as u
from rawlsing_next.tests import test_pre553_s04_partially_identified_repertoire as pt
from rawlsing_next.tests import test_pre553_s04_uncertain_repertoire as ut
from rawlsing_next.pre553_empirical_objects import canonical_json, semantic_hash

CELLS=('A_AND_B','A_ONLY','B_ONLY','NEITHER')
SETS=tuple(c for n in range(5) for c in combinations(CELLS,n))
QUESTIONS=tuple(product(SETS,SETS))
ALL=CELLS

def rat(v):return F(v['numerator'],v['denominator'])
def interval(v):return tuple(rat(v[k]) for k in ('lower','upper'))
def lattice(n,al,au,bl,bu):
    # Independent enumeration of all 4-cell integer probability tables.
    for x in range(n+1):
      for y in range(n-x+1):
        if not al<=F(x+y,n)<=au:continue
        for z in range(n-x-y+1):
          if bl<=F(x+z,n)<=bu:yield dict(zip(CELLS,map(lambda v:F(v,n),(x,y,z,n-x-y-z))))

def compare(result,table,questions=QUESTIONS):
    assert len(result['answers'])==len(questions) and result['selected_coupling'] is None
    for answer,(e,g) in zip(result['answers'],questions):
        ds=[sum((v[c] for c in g),F(0)) for v in table]
        ns=[sum((v[c] for c in e if c in g),F(0)) for v in table]
        assert interval(answer['conditioning_mass_interval'])==(min(ds),max(ds))
        vals=[n/d for n,d in zip(ns,ds) if d]
        if not vals:
            assert answer['interval'] is None and answer['identification']=='UNDEFINED'
            continue
        assert interval(answer['interval'])==(min(vals),max(vals))
        assert answer['conditioning_state']==('ZERO_POSSIBLE__BOUND_WHERE_DEFINED' if min(ds)==0 else 'STRICTLY_POSITIVE')
        for k,v in answer['extremal_witnesses'].items():
            w={c:rat(v[c]) for c in CELLS}; assert w in table
            assert sum(w[c] for c in e if c in g)/sum(w[c] for c in g)==rat(answer['interval'][k])

@pytest.fixture
def finite():
    a,b=pt._observed('b11-a',7),pt._observed('b11-b',6)
    reg,auth=pt._bridge(a,b)
    src=dict(left=a,right=b,left_event_cell='1',right_event_cell='1',authority_registry=reg,common_frame_authority_ref=auth)
    return pt._ask(a,b,reg,auth),src

def uncertain(**kw):
    f=ut._setup(**kw);a,b,reg,la,ra,bridge=f
    src=dict(left=a,right=b,left_event_cell='1',right_event_cell='1',registry=reg,left_interval_authority=la,right_interval_authority=ra,common_population_authority=bridge)
    return ut._invoke(f),src

def test_finite_all_256_event_condition_pairs(finite):
    r,src=finite
    with patch.object(p,'replay_unobserved_overlap',wraps=p.replay_unobserved_overlap) as replay:
        out=p.ask_partial_repertoire_events(relation=r,questions=QUESTIONS,**src)
        assert replay.call_count==1
    compare(out,list(lattice(10,F(7,10),F(7,10),F(6,10),F(6,10))))
    def ask(e,g=ALL):return out['answers'][QUESTIONS.index((e,g))]
    assert interval(ask(CELLS[:3])['interval'])==(F(7,10),F(1))
    assert interval(ask(CELLS[:2])['interval'])==(F(7,10),F(7,10))
    assert interval(ask(('A_ONLY',),('A_ONLY','B_ONLY'))['interval'])==(F(4,7),F(1))
    print('Q018 256 event/condition pairs, one replay; union [7/10,1], A exactly 7/10, A-only given disagreement [4/7,1]')

@pytest.mark.parametrize('ranges',[(F(3,5),F(4,5),F(1,2),F(7,10)),(F(0),F(1),F(0),F(1)),(F(0),F(0),F(1,2),F(1,2)),(F(1,5),F(4,5),F(1,5),F(4,5))])
def test_uncertain_all_pairs_against_lattice(ranges):
    al,au,bl,bu=ranges
    r,src=uncertain(l_interval=(p._fraction(al),p._fraction(au)),r_interval=(p._fraction(bl),p._fraction(bu)))
    with patch.object(u,'replay_uncertain_unobserved_overlap',wraps=u.replay_uncertain_unobserved_overlap) as replay:
        out=u.ask_uncertain_repertoire_events(relation=r,questions=QUESTIONS,**src)
        assert replay.call_count==1
    assert rat(out['simultaneous_coverage_lower_bound'])==F(9,10)
    # All rectangle/diagonal vertices are on this 10-point lattice for these ranges.
    compare(out,list(lattice(10,*ranges)))
    print('Q020 256 event/condition pairs exact',ranges)

def test_replay_holds_forgery_and_bad_request(finite):
    r,src=finite;q=((CELLS[:3],ALL),)
    for bad in ((),((('UNKNOWN',),ALL),),((('A_ONLY','A_ONLY'),ALL),),((['A_ONLY'],ALL),)):
        with pytest.raises(ValueError):p.ask_partial_repertoire_events(relation=r,questions=bad,**src)
    with pytest.raises(ValueError):p.ask_partial_repertoire_events(relation=r,questions=q,**{**src,'authority_registry':None})
    m=r.material();m['countercouplings']['LOWER_EXTREME']['A_AND_B']=p._fraction(F(0));forged=p.PartiallyIdentifiedRepertoire(canonical_json(m),semantic_hash(m))
    with pytest.raises(ValueError):p.ask_partial_repertoire_events(relation=forged,questions=q,**src)
    held=p.identify_unobserved_overlap(**{**src,'authority_registry':None});got=p.ask_partial_repertoire_events(relation=held,questions=q,**{**src,'authority_registry':None})
    assert got['answers'][0]['interval'] is None and got['answers'][0]['identification']=='HELD'
    r,s=uncertain(); m=r.material();m['left_issued_population_interval']['parameter_lower']=p._fraction(F(0));forged=u.UncertainRepertoire(canonical_json(m),semantic_hash(m))
    with pytest.raises(ValueError):u.ask_uncertain_repertoire_events(relation=forged,questions=q,**s)
    with pytest.raises(ValueError):u.ask_uncertain_repertoire_events(relation=r,questions=q,**{**s,'common_population_authority':None})
    h=u.identify_uncertain_unobserved_overlap(**{**s,'common_population_authority':None});got=u.ask_uncertain_repertoire_events(relation=h,questions=q,**{**s,'common_population_authority':None})
    assert got['answers'][0]['interval'] is None and got['simultaneous_coverage_lower_bound'] is None
