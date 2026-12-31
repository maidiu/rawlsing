"""Canonical Pass 3.3 Unified noun-free structural data structures.

No world, household, survey, scheduler, biological/medical, ideological, or LLM-vendor nouns or imports.
"""
from dataclasses import dataclass, field
from germ import Motion, Pattern, Receipt, Result, View, Words
from person import Attempt

MINUTES_PER_STROKE_GAIN = 180
OSSIFICATION_DU_MINUTES = 1440

ROOT_RELATIONS = frozenset({
    'SUPPORTS',
    'SUBORDINATES',
    'VIOLATES',
    'QUARANTINES_FROM',
    'SUBORDINATES_AS_CAPITAL',
})

METABOLIC_MODES = frozenset({'CIRCULATORY', 'INSULATING_EXTRACTIVE', 'ZERO_MUTUALITY_OBJECTIFICATION'})
EXISTENTIAL_MODES = frozenset({'ORDINARY', 'ROOT_FIDELITY_UNDER_HAZARD', 'TRAPPED_STRAIN_TERMINATION'})
NORMALIZATION_POSTURES = frozenset({
    'ACTIVE_OPPOSITION',
    'MASKED_DISSENT',
    'NORMALIZED_ACCOMMODATION',
    'BURNED_OUT_QUIETISM',
    'COLLECTIVE_RUPTURE',
    'EXTRACTIVE_TOKEN_CAPTURE',
})
GRAVITY_OUTCOMES = frozenset({
    'HELD_BELOW_THRESHOLD',
    'MOLTEN_ROOT_RUPTURE',
    'PERFORMATIVE_LEGACY_SALVAGE',
    'UNFLINCHING_CONTINUATION',
    'PATRON_MODERATED_COMPROMISE',
})
BIFURCATION_REGIMES = frozenset({
    'DETERMINED_SINGLE',
    'OPEN_UNRESOLVED_RIVALRY',
    'VYGOTSKY_AUXILIARY_OR_CLINAMEN',
    'SHI_CRITICAL_BAND_TIPPING',
    'ABSOLUTE_HORIZON_SYNTHESIS_WARRANT',
})
CONTRADICTION_DISPOSITIONS = frozenset({
    'HELD_OPEN_GERMINATING',
    'COMPARTMENTALIZED',
    'SELF_CLOSETED_MASKED',
    'PREMATURE_SELF_PERSUASION',
    'MULCHED_COSMOS_RECAST',
})


@dataclass(frozen=True)
class ProductSurface:
    """Observable product stripped of raw world container indices (Fix B2-c, Seam 2)."""
    place: str
    feature_sig: tuple[str, ...]
    marks: Words
    shape: tuple[int, ...] = ()
    origin_cues: Words = ()
    portable: bool = False


@dataclass(frozen=True)
class StrainVector:
    """Five-channel strain conserving lossless compatibility with Result.strain (before, peak, after) (U7)."""
    physical_pain: tuple[int, int, int] = (0, 0, 0)
    moral_betrayal: tuple[int, int, int] = (0, 0, 0)
    status_humiliation: tuple[int, int, int] = (0, 0, 0)
    sacred_violation: tuple[int, int, int] = (0, 0, 0)
    enclosure_saturation: tuple[int, int, int] = (0, 0, 0)

    @property
    def total_triple(self) -> tuple[int, int, int]:
        cols = zip(
            self.physical_pain,
            self.moral_betrayal,
            self.status_humiliation,
            self.sacred_violation,
            self.enclosure_saturation,
        )
        b, p, a = (int(sum(c)) for c in cols)
        return (b, p, a)


@dataclass
class RootEdge:
    """Directed structural dependency between two Centers across places (U1, U10, Brake B2, Remont 6.8)."""
    edge_id: str
    source_center: int
    target_center: int
    kind: str
    origin_ref: int
    mass_minutes: int = 180
    hysteretic_threshold: int = 720
    accumulated_counter_load: int = 0
    active: bool = True
    ossification_index: float = 0.0
    uninterrogated_repetitions_min: int = 0

    def __post_init__(self) -> None:
        if self.kind not in ROOT_RELATIONS:
            raise ValueError(f'INVALID_ROOT_RELATION:{self.kind}')


@dataclass(frozen=True)
class ContenderAfterlife:
    """Conserved subterranean residual load when a recruited contender loses executive selection (U1, Remont 6.5)."""
    ref: int
    center: int
    place: str
    route_sig: tuple
    defeated_by_center: int | None
    residual_load: int
    discharged: bool = False


@dataclass
class SubordinatedExclusion:
    """Dormant/gate-held exclusion replacing permanent deletion (U8)."""
    cause_ref: int
    cue: Words
    suppressed_act: Words
    holding_center: int | None = None
    dormant: bool = True
    reactivated_ref: int | None = None


@dataclass(frozen=True)
class CoverMask:
    """Strategic public or internal self-tip issuance seam distinct from inner Root endorsement (U6, Brake B3, Remont 6.10)."""
    public_words: Words
    audience_cues: Words
    endorsed_center: int | None
    mask_source_center: int | None
    bandwidth_tax_per_mille: int
    quarantine_edge_id: str | None = None
    vicarious_violates_load: int = 0
    self_directed: bool = False


@dataclass(frozen=True)
class PrivateTipAct:
    """Actor-owned private rehearsal, comparison, or symbolic recombination re-entering Germ (U2, R3 §3.5)."""
    kind: str
    place: str
    milieu: Words
    source_refs: tuple[int, ...]
    composed_words: Words
    target_centers: tuple[int, ...]


@dataclass(frozen=True)
class PeriodSedimentP3:
    """Non-episodic Mode-2 practice, dispositional drift, & security-stabilization ossification record (U5, Remont 6.8)."""
    period_id: str
    after_ref: int
    center: int
    anchor_ref: int
    active_minutes: int
    root_mass_delta: int = 0
    gate_tightening_delta: int = 0
    wear_delta_per_mille: int = 0
    metabolic_mode: str = 'CIRCULATORY'
    security_utility_coupling: float = 0.0
    cross_field_interrogated: bool = False

    def __post_init__(self) -> None:
        if self.metabolic_mode not in METABOLIC_MODES:
            raise ValueError(f'INVALID_METABOLIC_MODE:{self.metabolic_mode}')


@dataclass
class SomaticEnvelopeP3:
    """Pure algebraic Layer II / III / V dynamic envelope & target-indexed co-subjectivity (Remont 6.2)."""
    saliency_threshold: float = 0.50
    autonomic_gain: float = 0.50
    aperture_baseline: float = 1.00
    wanting: float = 0.80
    liking: float = 0.80
    vigilance_wm: float = 0.80
    short_burst_skill: float = 0.80
    metacognitive_gauge: float = 0.80
    continuous_active_hours: float = 8.0
    strain_masking: float = 0.0
    allostatic_wear: float = 0.05
    drive_attenuation: float = 0.10
    sustained_load_ticks: int = 0
    lethal_harm_gate_floor: float = 0.85
    co_subjectivity: dict[str, float] = field(default_factory=dict)
    baseline_human_kappa: float = 0.35


@dataclass
class NormalizationStateP3:
    """Temporally-compounding multi-period Iceberg & RŪḤ-field normalization/radicalization state (Remont 6.3, 6.5)."""
    edge_id: str
    oppositional_root_mass: float
    dominant_habit_mass: float = 0.0
    chronic_dissonance_strain: float = 0.0
    effective_bridge: float = 0.0
    posture: str = 'ACTIVE_OPPOSITION'

    def __post_init__(self) -> None:
        if self.posture not in NORMALIZATION_POSTURES:
            raise ValueError(f'INVALID_NORMALIZATION_POSTURE:{self.posture}')


@dataclass(frozen=True)
class MaterialGravityStepP3:
    """Single-step continuous material/reputational gravity, complicity damping, and molten ignition ledger (Remont 6.4)."""
    step_index: int
    effective_root_force: float
    effective_stay_gravity: float
    dripped_afterlife_load: int
    stored_afterlife_total: int
    net_rupture_drive: float
    outcome: str

    def __post_init__(self) -> None:
        if self.outcome not in GRAVITY_OUTCOMES:
            raise ValueError(f'INVALID_GRAVITY_OUTCOME:{self.outcome}')


@dataclass(frozen=True)
class EmbodiedSharingReceiptP3:
    """Embodied scarce-provision halving receipt fusing Tip -> Body -> RŪḤ (Remont 6.5)."""
    ref: int
    co_actor_id: str
    center_id: int
    reserve_before: float
    shared_delta: float
    scarcity_multiplier: float
    root_mass_forged: int
    kappa_after: float
    cushion_after: float


@dataclass(frozen=True)
class BifurcationResolutionP3:
    """Near-tie bifurcation outcome conserving open rivalry when un-mediated (Remont 6.7)."""
    regime: str
    selected_place: str | None
    auxiliary_sign_used: bool
    clinamen_stamped: float | None
    shi_critical_tipped: bool
    warrant_horizon_synthesis: bool
    colliding_centers: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        if self.regime not in BIFURCATION_REGIMES:
            raise ValueError(f'INVALID_BIFURCATION_REGIME:{self.regime}')


@dataclass(frozen=True)
class HorizonSynthesisReceiptP3:
    """Finite supra-ordinate mediating Center genesis record (Remont 6.6)."""
    ref: int
    horizon_center_id: int
    finite_prior_centers: tuple[int, ...]
    dissolved_violates_edges: tuple[str, ...]
    discharged_afterlife: int
    composed_words: Words
    source_refs: tuple[int, ...] = ()
    reindexed_cosmos_centers: tuple[int, ...] = ()


@dataclass
class OpenContradictionP3:
    """Held open contradiction between colliding Centers germinating through quotidian mulching (Remont 6.10)."""
    contradiction_id: str
    center_a: int
    center_b: int
    held_since_ref: int
    tamim_at_entry: float
    disposition: str
    mulch_refs: tuple[int, ...] = ()
    mulched_domains: tuple[str, ...] = ()
    mulched_centers: tuple[int, ...] = ()
    dissonance_load: float = 0.0
    cosmos_horizon_center: int | None = None

    def __post_init__(self) -> None:
        if self.disposition not in CONTRADICTION_DISPOSITIONS:
            raise ValueError(f'INVALID_CONTRADICTION_DISPOSITION:{self.disposition}')


@dataclass
class CongealedWorkBond:
    """Objectified living effort / will-investment attachment to a produced artifact, idea, or scaffolded skill (Remont 6.11)."""
    bond_id: str
    origin_ref: int
    center_id: int
    product_sig: tuple[str, ...]
    invested_effort_minutes: int
    endorsement_share: float
    co_producers: tuple[str, ...] = ()
    vitality_charge: float = 0.0
    expropriated: bool = False


@dataclass(frozen=True)
class ScaffoldedAchievementReceiptP3:
    """Triadic scaffolding co-celebration vs. separate-will learner method variation receipt (Remont 6.11)."""
    ref: int
    bond_id: str
    caretaker_center_id: int
    learner_id: str
    learner_varied_method: bool
    metabolic_mode: str
    outcome: str
    kappa_after: float
    strain_peak: int


@dataclass(frozen=True)
class ConstrainedMediationReceiptP3:
    """Conditional sequence/timing/authority mediation & obstructed own-exercise self-constitution receipt (Remont 6.11)."""
    ref: int
    primary_center_id: int
    authority_center_id: int
    status: str
    corridor_opened: bool
    fluency_bonus_after: int
    conserved_afterlife_delta: int


@dataclass(frozen=True)
class ReturnP3:
    """Return link extended with dissolution/transformation product signature (Astra Omission II, U1)."""
    start: int
    interruption: int
    witnessed: int
    resumed: int
    power: tuple
    alternatives: tuple
    transformed_product_sig: tuple[str, ...] = ()


@dataclass(frozen=True)
class IssuedTurn:
    """Coupled public issuance and optional CoverMask record (U6)."""
    attempt: Attempt
    public_words: Words
    mask: CoverMask | None = None


@dataclass(frozen=True)
class SituationP3:
    surfaces: tuple[View, ...]
    products: tuple[ProductSurface, ...] = ()
    somatic: tuple = ()
    world_hazard: float = 0.0
    threat_cues: Words = ()
    communal_synchrony: float = 0.0


@dataclass(frozen=True)
class DecisionP3:
    attempts: dict[str, Attempt]
    selected: str | None
    grounds: str
    sources: tuple = ()
    defeated_contenders: tuple[ContenderAfterlife, ...] = ()
    cover_mask: CoverMask | None = None
    existential_mode: str = 'ORDINARY'
    warrant_packet: bool = False
    bifurcation: BifurcationResolutionP3 | None = None
