from records import make

science=make('C35_TARGET_FAMILY','''@dataclass(frozen=True)
class Snapshot:
    basis: Basis
    axes: tuple[Axis,...]
    bounds: tuple[Bound,...]
''')
participation=make('C97_SITUATED_PARTICIPATION','''@dataclass(frozen=True)
class Condition:
    key: str
    template: str
    role: str
    first: int
    last: int
    bearers: tuple[str, ...] | None  # explicit all-matching modeled slots if None
    profile: object  # exact source-interpreted Event
    axes: tuple  # exact (axis, reference, reading) correspondence
    warrant: str  # independently warranted hypothetical participation prerequisite
    component: str | None = None  # exact mapped institutional role for a joined root
''')
inquiry=make('C104_JOINT_INQUIRY','''@dataclass(frozen=True)
class Receipt:
    inquiry: Inquiry
    question: Question
    value: object  # full projected count table or strict bool
    source: str
    warrant: str
''')
