"""Controlled C155 projection: exact existing forest and screen operands."""
from types import SimpleNamespace as N
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C155_SCREENED_BRANCHING_LIFE import _project

def fixture():
    def witness(e,table):return N(episode=e,table=table)
    a,b,c,d=(witness(e,t) for e,t in (('a',0),('b',1),('b',2),('d',0)))
    local=N(profiles=(N(scope=('B',),entrance_ref='packetB',profile=('x',),witnesses=(b,c)),
                      N(scope=('B',),entrance_ref='other',profile=('x',),witnesses=(c,))))
    other=N(profiles=(N(scope=('D',),entrance_ref='packetD',profile=('x',),witnesses=(d,)),))
    p=N(nodes=(('a',('A',),'packetA',('x',)),('b',('B',),'packetB',('x',)),
               ('d',('D',),'packetD',('x',))),staffings=((a,),(c,),(d,)))
    prefix=N(nodes=p.nodes[:2],staffings=p.staffings[:2])
    leaf=N(route=(0,0,0),chain=N(paths=(p,),stopped=((1,prefix,'NO_CONTINUING_LOCAL_PATH'),)))
    forest=N(locals=((N(),),(local,),(other,)),leaves=(leaf,))
    e=N(episode='b',scope=('B',),profile_witnesses=((0,(0,1)),(1,(0,))),
        accounts=('contradicted','surviving'),unadmitted_rivals=(),unsearched_rivals=('r3',))
    f=N(episode='d',scope=('D',),profile_witnesses=((0,(0,)),),
        accounts=('different scientific context',))
    screens={(1,0):N(local=local,episodes=(e,),state='COMPLETE_BOUNDED_SCREENED_PROFILE_READ'),
             (2,0):N(local=other,episodes=(f,),state='COMPLETE_BOUNDED_SCREENED_PROFILE_READ')}
    return forest,screens

def test_exact_middle_witness_and_stopped_prefix_no_account_multiplication():
    forest,screens=fixture();rows,state=_project(forest,screens,evidence_budget=5)
    assert state=='COMPLETE_BOUNDED_PATH_EVIDENCE' and len(rows)==2
    a,b=rows
    assert not a.stopped and b.stopped and b.nodes==a.nodes[:2]
    assert a.nodes[0].state=='UNSEARCHED_NO_COMPOUND_SCREEN'
    assert a.nodes[1].witness_indices==((0,(1,)),)
    assert a.nodes[2].witness_indices==((0,(0,)),)
    assert a.state==b.state=='ALL_OFFERED_SUCCESSOR_SCREENS_RETAINED'
    screens[1,0].episodes[0].accounts=('surviving',)
    screens[1,0].episodes[0].unadmitted_rivals=('revoked',)
    assert _project(forest,screens,evidence_budget=5)[0]==rows
    assert _project(forest,screens,evidence_budget=4)==((),'HELD_SCREENED_PATH_EVIDENCE_BUDGET')

def test_held_and_unsearched_are_not_negative_material_results():
    forest,screens=fixture();del screens[2,0]
    screens[1,0]=N(local=None,episodes=(),state='HELD_NO_ADMISSIBLE_SCREENED_SUCCESSOR')
    rows,_=_project(forest,screens,evidence_budget=5)
    assert [x.state for x in rows[0].nodes]==['UNSEARCHED_NO_COMPOUND_SCREEN',
               'HELD_COMPOUND_SCREEN','UNSEARCHED_NO_COMPOUND_SCREEN']
    assert rows[0].state=='PARTIAL_OR_HELD_SUCCESSOR_SCREENING'
    assert len(forest.leaves[0].chain.paths)==1

def test_reject_foreign_screen_omission_and_changed_exact_staffing():
    for fault in ('foreign','omitted','scope','witness','duplicate'):
        forest,screens=fixture();s=screens[1,0]
        if fault=='foreign':s.local=N(profiles=s.local.profiles)
        if fault=='omitted':s.episodes=()
        if fault=='scope':s.episodes[0].scope=('wrong',)
        if fault=='witness':s.episodes[0].profile_witnesses=((0,(0,)),)
        if fault=='duplicate':s.episodes=s.episodes*2
        with pytest.raises(DiscoveryHold):_project(forest,screens,evidence_budget=5)
