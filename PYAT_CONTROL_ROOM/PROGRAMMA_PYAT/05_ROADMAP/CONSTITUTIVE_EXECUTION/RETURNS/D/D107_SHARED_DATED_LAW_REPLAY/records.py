from dataclasses import dataclass
from types import ModuleType
import sys

def make(name,body):
    m=ModuleType(name);sys.modules[name]=m;m.__dict__.update(dataclass=dataclass)
    exec('from __future__ import annotations\n'+body,m.__dict__);return m

material=make('C67_MATERIAL_DISCOVERY','''@dataclass(frozen=True)
class Resource:
    key: str
    unit: str
    account: str


@dataclass(frozen=True)
class RecipeDomain:
    practice: str
    resource: str
    uses: tuple[int, int]
    yields: tuple[int, int]
    warrant: str


@dataclass(frozen=True)
class Ledger:
    key: str
    regime: str
    tick: int
    resource: str
    occurrences: tuple[tuple[str, int], ...]
    opening: int | None
    after_debit: int | None
    closing: int | None
    external_debit: tuple[int, int]
    external_credit: tuple[int, int]
    receipt: str
    coverage: str  # complete occurrence census for this account and tick


@dataclass(frozen=True)
class Premise:
    site: str
    regime: str
    as_of: int
    resources: tuple[Resource, ...]
    domains: tuple[RecipeDomain, ...]
    warrant: str


@dataclass(frozen=True)
class Recipe:
    practice: str
    resource: str
    uses: int
    yields: int


@dataclass(frozen=True)
class Discovery:
    premise: Premise
    evidence: tuple[Ledger, ...]
    alternatives: tuple[tuple[Recipe, ...], ...]
    state: str
    visited: int
    # No probabilities, no assertion of the true institution.
''')
gate=make('C69_CONTROL_CONSTITUTION','''@dataclass(frozen=True)
class GatePremise:
    site: str
    regime: str
    gate: str
    as_of: int
    actors: tuple[str, ...]
    warrant: str  # deterministic monotone availability within this regime

@dataclass(frozen=True)
class Decision:
    key: str
    premise: GatePremise
    tick: int
    available: tuple[str, ...]
    authorized: bool
    receipt: str
    coverage: str  # complete exact availability census; authorization alone

@dataclass(frozen=True)
class GateRule:
    coalitions: tuple[tuple[str, ...], ...]  # inclusion-minimal winning coalitions

    def permits(self, available):
        have = set(available)
        return any(set(c) <= have for c in self.coalitions)

@dataclass(frozen=True)
class GateDiscovery:
    premise: GatePremise
    decisions: tuple[Decision, ...]
    alternatives: tuple[GateRule, ...]
    forced_yes: tuple[tuple[str, ...], ...]  # minimal observed positive cones
    forced_no: tuple[tuple[str, ...], ...]  # maximal observed negative cones
    state: str
    visited: int

@dataclass(frozen=True)
class GateBinding:
    discovery: GateDiscovery
    opportunity: str
    grant_tick: int
    office: str
    warrant: str  # modeled use of this authorization at this opportunity

@dataclass(frozen=True)
class Filing:
    key: str
    coalition: tuple[str, ...]
    warrant: str  # actual modeled access to this exact successful-grant channel
    uses: tuple[tuple[str,int], ...] = ()
    requires: tuple[tuple[str,int], ...] = ()
    burdens: tuple[tuple[str,int], ...] = ()
    excludes: tuple[str, ...] = ()  # other filing keys within the same menu

@dataclass(frozen=True)
class FilingMenu:
    binding: GateBinding
    filings: tuple[Filing, ...]
    warrant: str  # complete prospective channel census, not the law itself

@dataclass(frozen=True)
class Constitution:
    material: Discovery
    schedule: Schedule
    gates: tuple[GateBinding, ...]
    warrant: str  # explicit product compatibility hypothesis, not independence proved
    filings: tuple[FilingMenu, ...] = ()
    reforms: tuple = ()  # independently warranted conditional prospective institutional effects
''')
history=make('C72_HISTORICAL_FORMATION','''@dataclass(frozen=True)
class GateEvidence:
    premise: object
    decisions: tuple

@dataclass(frozen=True)
class Epoch:
    tick: int
    material: object
    ledgers: tuple
    gates: tuple[GateEvidence, ...]
    warrant: str

@dataclass(frozen=True)
class Lineage:
    before: tuple[str, ...]
    after: tuple[str, ...]
    warrant: str  # independent relation-identity/formation correspondence

@dataclass(frozen=True)
class Continuity:
    before: int
    after: int
    resources: tuple[Lineage, ...]
    accounts: tuple[Lineage, ...]
    practices: tuple[Lineage, ...]
    gates: tuple[Lineage, ...]
    controllers: tuple[Lineage, ...]
    warrant: str

@dataclass(frozen=True)
class TransitionShape:
    before: int
    after: int
    changes: tuple  # admitted lineage and changed association witnesses
    # These are modeled structural changes, not observed event dates.

@dataclass(frozen=True)
class HistoryIntent:
    site: str
    epochs: tuple[Epoch, ...]
    max_changes: int
    correspondence: str  # stable account/unit/practice/controller identities across dates
    product_warrant: str  # bounded independent material/control conjunction, not causal proof
    continuities: tuple[Continuity, ...] = ()  # explicit evolving identities; legacy fixed identity otherwise

@dataclass(frozen=True)
class State:
    recipes: tuple
    rules: tuple  # keyed by gate identity, not regime-specific receipt

@dataclass(frozen=True)
class Formation:
    intent: HistoryIntent
    discoveries: tuple  # exact material and gate families, including defeats/holds
    states: tuple  # local complete alternative sets
    layers: tuple  # reachable and end-extendible (state index, cumulative changes)
    edges: tuple  # exact successive layer edges, each pair a complete history transition
    minimum_changes: int | None
    path_count: int | None
    state: str
    grade: str = 'BOUNDED_COMPATIBLE_HISTORIES__NOT_ACTUAL_DETERMINATION'
    identity_changes: tuple[TransitionShape, ...] = ()
''')
role=make('C93_SITUATED_OPPORTUNITIES','''@dataclass(frozen=True)
class Template:
    key: str
    practice: str
    roles: tuple[str, ...]
    distinct: tuple[tuple[str,str], ...]
    veto_roles: tuple[str, ...]
    requires: tuple[tuple[str,int], ...]
    burdens: tuple[tuple[str,int], ...]  # role burden, accumulated for one bearer
    gate: str | None
    office: str | None
    filings: tuple[Filing, ...]  # explicit complete modeled filing channel menu
    warrant: str


@dataclass(frozen=True)
class Window:
    template: str
    tick: int
    grant_tick: int | None
    exclusive: bool  # at most one assignment realizes this same physical opportunity
    warrant: str


@dataclass(frozen=True)
class Access:
    bearer: str
    available: bool | None  # unknown is retained, not a favorable assumption
    receipt: str
    warrant: str


@dataclass(frozen=True)
class RoleMenu:
    template: str
    tick: int
    role: str
    candidates: tuple[Access, ...]
    warrant: str  # complete bounded candidate inventory, not population coverage


@dataclass(frozen=True)
class Constraint:
    template: str
    tick: int
    roles: tuple[str, ...]
    allowed: tuple[tuple[str, ...], ...]
    warrant: str  # independent joint modeled role compatibility


@dataclass(frozen=True)
class Collision:
    key: str
    roles: tuple[tuple[str,str], ...]  # same bearer at same tick cannot realize both roles
    warrant: str


@dataclass(frozen=True)
class Search:
    history: Formation | Family
    edition: str
    stocks: tuple[tuple[str,int], ...]
    templates: tuple[Template, ...]
    windows: tuple[Window, ...]
    menus: tuple[RoleMenu, ...]
    constraints: tuple[Constraint, ...]
    collisions: tuple[Collision, ...]
    warrant: str


@dataclass(frozen=True)
class Assignment:
    template: str
    tick: int
    roles: tuple[tuple[str,str], ...]
''')
