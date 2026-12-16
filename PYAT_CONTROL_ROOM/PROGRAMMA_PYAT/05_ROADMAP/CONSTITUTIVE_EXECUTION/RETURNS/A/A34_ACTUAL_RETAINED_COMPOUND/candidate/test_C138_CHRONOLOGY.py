"""Chronology is independent of empirical comparability and staffing."""
from dataclasses import replace
from types import SimpleNamespace as N
import pytest
from C133_TEMPORAL_FORMATION_RECIPIENT import chronology
from C134_PROFILE_TEMPORAL_PATH import _join
from C136_CONTINUING_PROFILE_LIFE import _chain
from test_C134_PROFILE_TEMPORAL_PATH import fixture as adjacent_fixture
from test_C136_CONTINUING_PROFILE_LIFE import fixtures

F='QUALIFIED_FORWARD_DATE_ORDER'
U='UNRESOLVED_STRICT_DATE_ORDER'
X='CONTRADICTED_DATED_FORWARD_SUCCESSION'
H='UNRESOLVED_TIME_GEOMETRY'

def temporal(state,order=None,science='NOT_COMPARABLE'):
    return {'comparability':{'geometry': 'REFUSED' if state=='REFUSED' else
             {'state':state,'strict_order':order},'comparability_status':science},
             'movement':None}

def test_geometry_classification_and_pairing():
    for geometry,order,grade in (('LEFT_BEFORE_RIGHT','LEFT_BEFORE_RIGHT',F),
             ('RIGHT_BEFORE_LEFT','RIGHT_BEFORE_LEFT',X),('IDENTICAL',None,U),
             ('OVERLAP',None,U),('REFUSED',None,H)):
        for science in ('NOT_COMPARABLE','COMPARABLE'):
            receipt=temporal(geometry,order,science)
            assert chronology(receipt)==grade
            base,rule=adjacent_fixture()
            base.chronology=grade
            base.temporal=receipt
            out=_join(base,rule,budget=10)
            assert out.chronology==grade
            if grade==X:
                assert out.state==X and not out.witnesses and out.visited==0
                assert out.base.transitions==base.transitions
            else:
                assert out.state=='COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS'
                assert len(out.witnesses)==2 and all(w.chronology==grade for w in out.witnesses)
                assert out.base.temporal['movement'] is None

def test_continuing_grade_and_reversed_edge():
    plan,edge,pair,a,b,b2,c=fixtures()
    first=edge('a','b',(a,),(b,));second=edge('b','c',(b,),(c,))
    for x in (F,U,H):
        for y in (F,U,H):
            first.chronology=x;second.chronology=y
            out=_chain(plan,(pair(first),pair(second)),join_budget=10,path_budget=10)
            path,=out.paths
            assert path.chronology==(x,y)
            assert path.dated_progression is (x==y==F)
            assert path.grade=='ALL_LOCAL_PATHS_QUALIFIED'
            assert path.probability is None
    reverse=N(state=X,witnesses=(),base=N(chronology=X,transitions=('preserved material',)))
    out=_chain(plan,(pair(first),reverse),join_budget=10,path_budget=10)
    assert out.state=='CONTRADICTED_DATED_LIFE_PATH' and not out.paths
    assert out.pairs[-1].base.transitions==('preserved material',)

def test_actual_f7_extent_authority_geometry(monkeypatch):
    # Incumbent generated S04/P07 court, not a fabricated comparison result.
    import A20_TEMPORAL_JOINT_COURT as a
    import temporal_method_candidate as incumbent
    monkeypatch.setattr(a,'C',incumbent);monkeypatch.setattr(a.t,'CAND',incumbent)
    l=a.from_counts('C138-DATE-L',{(0,0):2,(1,1):2})
    r=a.from_counts('C138-DATE-R',{(0,1):2,(1,0):2})
    for flags,expect in (({},F),({'reverse':True},X),({'overlap':True},U)):
        scope,ts=a.scope((0,1),1,**flags)
        for fail in ((),('instrument_release_and_route',)):
            _,p,reg=a.qualify(l,r,scope,ts,fail=fail)
            receipt=a.compare(l,r,scope,p,reg)
            assert chronology(receipt)==expect
            assert (receipt['movement'] is not None)==(expect==F and not fail)
    scope,ts=a.scope((0,1),1)
    # Missing exact time evidence authority, while independent instrument
    # attestations remain current. No inferred geometry from numeric extents.
    _,p,reg=a.qualify(l,r,scope,ts[1:])
    receipt=a.compare(l,r,scope,p,reg)
    assert chronology(receipt)==H and receipt['movement'] is None
    ltime,la=a.t._interval_time('C138-left-overlap',0,20)
    rtime,ra=a.t._interval_time('C138-right-overlap',10,30)
    scope={**scope,'left_time':ltime,'right_time':rtime}
    _,p,reg=a.qualify(l,r,scope,(la,ra))
    receipt=a.compare(l,r,scope,p,reg)
    assert chronology(receipt)==U and receipt['movement'] is None
