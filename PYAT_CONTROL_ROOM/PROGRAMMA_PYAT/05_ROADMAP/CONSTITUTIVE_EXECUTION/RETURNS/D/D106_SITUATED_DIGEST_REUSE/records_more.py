from records import make, material, gate, history, role
from dataclasses import dataclass

exec('''from __future__ import annotations
@dataclass(frozen=True)
class Opportunity:
    key: str
    practice: str
    tick: int
    parties: tuple[str, ...]
    veto: tuple[str, ...]
    receipt: str
    admitted: bool | None = True
    excludes: tuple[str, ...] = ()
    requires: tuple[tuple[str, int], ...] = ()
    burdens: tuple[tuple[str, int], ...] = ()


@dataclass(frozen=True)
class Schedule:
    premise: Premise
    edition: str
    stocks: tuple[tuple[str, int], ...]
    opportunities: tuple[Opportunity, ...]
    warrant: str
''',material.__dict__)
exec('''from __future__ import annotations
@dataclass(frozen=True)
class Prepared:
    search: Search
    assignments: tuple[tuple[Assignment,Opportunity], ...]
    schedule: Schedule | None
    constitution: Constitution | None
    visited: int
    collision_checks: int
    node_budget: int
    opportunity_budget: int
    collision_budget: int
    state: str
    grade: str = 'DERIVED_SITUATED_OPPORTUNITIES__EXTERNAL_ADMISSION_REQUIRED'
''',role.__dict__)
terminal=make('C73_RELATIONAL_POSITIONS','''@dataclass(frozen=True)
class TerminalIntent:
    formation: object
    constitution: object
    warrant: str  # prospective schedule under the terminal modeled laws
    derivation: object | None = None


@dataclass(frozen=True)
class LineageTerminalIntent:
    family: object
    constitution: object
    warrant: str  # common prospective schedule, no choice of historical lineage
    derivation: object | None = None
''')
joined=make('C74_INTERPENETRATION','''@dataclass(frozen=True)
class IdentityMap:
    component: str
    resources: tuple[tuple[str,str], ...]
    activities: tuple[tuple[str,str], ...]
    parties: tuple[tuple[str,str], ...]
    burdens: tuple[tuple[str,str], ...]
    warrant: str  # independent identity, unit and clock correspondence


@dataclass(frozen=True)
class Component:
    terminal: TerminalIntent | LineageTerminalIntent
    identities: IdentityMap


@dataclass(frozen=True)
class SharedAuthority:
    activity: str
    components: tuple[str, ...]
    warrant: str  # independent conjunction of obligations, not shared law identity


@dataclass(frozen=True)
class OriginChoice:
    scope: tuple
    lineage: tuple | None  # None denotes the single-history root
    terminal_state: object


@dataclass(frozen=True)
class JointOrigin:
    choices: tuple[OriginChoice, ...]  # in exact component order


@dataclass(frozen=True)
class HistoricalCompatibility:
    rows: tuple[JointOrigin, ...]
    warrant: str  # exhaustive modeled joint terminal support, not synchronized actual paths
    derivation: object | None = None  # exact C89 independently admitted inverse discovery


@dataclass(frozen=True)
class JoinIntent:
    site: str
    edition: str
    as_of: int
    components: tuple[Component, ...]
    compatibility: tuple[tuple[tuple, ...], ...] | None
    warrant: str  # explicit exhaustive compatibility or bounded product premise
    conjunctions: tuple[SharedAuthority, ...] = ()
    historical_compatibility: HistoricalCompatibility | None = None
''')
lineage=make('C86_LINEAGE_DISCOVERY','''@dataclass(frozen=True)
class Menu:
    kind: str
    links: tuple[tuple[str,str], ...]  # exhaustive bounded cross-date possibilities
    retire: tuple[str, ...]
    emerge: tuple[str, ...]
    max_before: int
    max_after: int
    joint_boundary: bool
    warrant: str


@dataclass(frozen=True)
class Member:
    side: str
    key: str


@dataclass(frozen=True)
class GroupFact:
    key: str
    kind: str
    left: Member
    right: Member
    together: bool  # co-lineage, not identical individual or physical object
    receipt: str
    warrant: str


@dataclass(frozen=True)
class BoundaryFact:
    key: str
    kind: str
    item: Member
    has_opposite: bool  # witnessed lineage presence/absence, never missing record
    receipt: str
    warrant: str


@dataclass(frozen=True)
class Adjacent:
    before: int
    after: int
    menus: tuple[Menu, ...]
    groups: tuple[GroupFact, ...]
    boundaries: tuple[BoundaryFact, ...]
    warrant: str


@dataclass(frozen=True)
class Search:
    site: str
    epochs: tuple[Epoch, ...]
    adjacent: tuple[Adjacent, ...]
    max_changes: int
    correspondence: str
    product_warrant: str
    warrant: str


@dataclass(frozen=True)
class Prepared:
    search: Search
    candidates: tuple[HistoryIntent, ...]
    visited_groups: int
    visited_nodes: int
    state: str
    grade: str='DERIVED_LINEAGE_HYPOTHESES__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Family:
    prepared: Prepared
    formations: tuple  # all searched candidate dispositions, not only viable ones
    state: str
    grade: str='BOUNDED_LINEAGE_AND_HISTORY_SUPPORT__NO_ACTUAL_SELECTION'
''')
revision=make('C95_SITUATED_ACCESS_REVISION','''@dataclass(frozen=True)
class Answer:
    template: str
    tick: int
    role: str
    bearer: str
    available: bool | None
    receipt: str
    warrant: str


@dataclass(frozen=True)
class Batch:
    root: TerminalIntent | LineageTerminalIntent
    answers: tuple[Answer, ...]
    warrant: str  # independently warranted evidence about the same dated access relations


@dataclass(frozen=True)
class Prepared:
    batch: Batch
    search: object | None
    changed: tuple
    unresolved: tuple[Answer, ...]
    contradictions: tuple[Answer, ...]
    state: str
    grade: str = 'DERIVED_SITUATED_ACCESS_UPDATE__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Revision:
    prepared: Prepared
    after: Opportunities
    grade: str = 'RECEIVED_BOUNDED_SITUATED_ACCESS_UPDATE__NO_ACTUAL_OCCURRENCE'
''')
course=make('C99_INTERINSTITUTIONAL_REPRODUCTION','''@dataclass(frozen=True)
class Stage:
    alternatives: tuple[tuple[str,str,str],...]  # component, template, claimant role
    first: int
    last: int
    warrant: str


@dataclass(frozen=True)
class Need:
    key: str
    bearer: str  # common mapped party identity, not a local name
    stages: tuple[Stage,...]
    continuity: tuple[Continuity,...]
    warrant: str


@dataclass(frozen=True)
class Search:
    root: JoinIntent
    needs: tuple[Need,...]
    warrant: str
''')
relation=make('C105_CORRELATED_ACCESS','''@dataclass(frozen=True)
class Relation:
    inquiry: object  # exact C104 Inquiry
    key: str
    axes: tuple       # offered empirical projections, in row order
    grants: tuple     # (original field scope, activity key), in row order
    rows: tuple       # (tuple of complete count projections, tuple of bools)
    source: str
    warrant: str      # independent warrant of complete allowed joint rows
''')
