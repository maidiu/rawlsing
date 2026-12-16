from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require
from C133_TEMPORAL_FORMATION_RECIPIENT import read as temporal_read

@dataclass(frozen=True)
class TransitionRule:
    temporal_plan: object
    earlier_profile_plan: object
    later_profile_plan: object
    bearer: str
    # Independently warranted permitted ordered pairs of complete local
    # canonical profile cells; None is an explicit open hypothesis, not
    # equivalence of states. Empty tuple means no modeled transition.
    allowed: tuple | None
    warrant: str

@dataclass(frozen=True)
class Witness:
    earlier_packet: object
    later_packet: object
    earlier_profile: tuple
    later_profile: tuple
    material: object
    earlier_staffing: tuple
    later_staffing: tuple
    historical_qualification: str
    grade: str='PAIRED_LOCAL_EXISTENTIAL_SUPPORT__HYPOTHETICAL_SAME_BEARER'
    individual_transition_probability: None=None

@dataclass(frozen=True)
class Reading:
    base: object
    rule: TransitionRule
    witnesses: tuple
    unmatched: tuple
    visited: int
    state: str
    selected: None=None
    individual_transition: None=None
    trajectory_probability: None=None
    actor_state_transition: None=None
