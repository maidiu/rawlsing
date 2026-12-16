"""Independent middle-law compatibility, not transitive pairwise possibility."""
from types import SimpleNamespace as N
from dataclasses import dataclass,replace
from C136_CONTINUING_PROFILE_LIFE import Plan,_chain

@dataclass(frozen=True)
class Local:
    episode: str
    table: tuple
    schedule: tuple
    qualified_without_unresolved_history: bool

def fixtures():
    a=Local('a',('left',),('work',),True)
    b=Local('b',('one',),('care',),True)
    b2=Local('b',('two',),('care',),False)
    c=Local('c',('right',),('study',),True)
    def edge(x,y,first,last):
        return N(material=N(predecessor=x,successor=y,left_scope=(x,),right_scope=(y,)),
            earlier_packet=x,later_packet=y,earlier_profile=(x,),later_profile=(y,),
            earlier_staffing=first,later_staffing=last)
    def pair(*ws):return N(witnesses=ws,state='COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS')
    plan=Plan(('ab','bc'),'conditional independent three-period life')
    return plan,edge,pair,a,b,b2,c

def test_shared_cut_witness_not_profile_label():
    plan,edge,pair,a,b,b2,c=fixtures()
    first=pair(edge('a','b',(a,),(b,)))
    second=pair(edge('b','c',(b2,),(c,)))
    out=_chain(plan,(first,second),join_budget=10,path_budget=10)
    assert not out.paths and out.visited==1
    assert out.stopped[0][-1]=='INCOMPATIBLE_SHARED_CUT_WITNESS'
    # An open earlier possibility contains both middle tables. Only the
    # shared actual middle witness survives and its uncertainty remains.
    first=pair(edge('a','b',(a,),(b,b2)))
    out=_chain(plan,(first,second),join_budget=10,path_budget=10)
    assert len(out.paths)==1 and out.paths[0].staffings==((a,),(b2,),(c,))
    assert out.paths[0].grade=='CONDITIONAL_HISTORY_UNRESOLVED'
    assert out.trajectory_probability is out.individual_transition is None
    exact=_chain(plan,(first,pair(edge('b','c',(b,),(c,)))),join_budget=10,path_budget=10)
    assert exact.paths[0].grade=='ALL_LOCAL_PATHS_QUALIFIED'

def test_budgets_and_held_paths_do_not_leak_positive():
    plan,edge,pair,a,b,b2,c=fixtures()
    first=pair(edge('a','b',(a,),(b,b2)))
    second=pair(edge('b','c',(b,),(c,)),edge('b','c',(b2,),(c,)))
    out=_chain(plan,(first,second),join_budget=1,path_budget=10)
    assert out.state=='HELD_MIDDLE_WITNESS_BUDGET' and not out.paths
    out=_chain(plan,(first,second),join_budget=10,path_budget=1)
    assert out.state=='HELD_PATH_BUDGET' and not out.paths
    out=_chain(plan,(first,N(state='HELD_INCOMPLETE_LOCAL_STAFFING')),join_budget=10,path_budget=10)
    assert out.state=='HELD_INCOMPLETE_ADJACENT_PATHS' and not out.paths
