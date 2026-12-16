from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require

@dataclass(frozen=True)
class Plan:
    rules: tuple  # ordered adjacent C134 TransitionRule
    warrant: str

@dataclass(frozen=True)
class Path:
    # Each node binds local episode, field scope, C6 entrance and full profile.
    nodes: tuple
    staffings: tuple  # exact local alternatives at each node
    transitions: tuple
    grade: str
    probability: None=None

@dataclass(frozen=True)
class Reading:
    plan: Plan
    pairs: tuple
    paths: tuple
    stopped: tuple
    visited: int
    state: str
    individual_transition: None=None
    trajectory_probability: None=None
    selected: None=None
    actor_state_transition: None=None

def _node(w,earlier):
    t=w.material
    return ((t.predecessor,t.left_scope,w.earlier_packet,w.earlier_profile) if earlier
            else (t.successor,t.right_scope,w.later_packet,w.later_profile))

def _grade(staffings):
    return ('ALL_LOCAL_PATHS_QUALIFIED' if all(any(w.qualified_without_unresolved_history for w in rows)
                                            for rows in staffings)
            else 'CONDITIONAL_HISTORY_UNRESOLVED')
