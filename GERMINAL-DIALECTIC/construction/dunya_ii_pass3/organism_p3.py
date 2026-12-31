"""Pass 3.1 Remont SomaticEnvelopeP3 bridge: pure algebraic membrane coupling, 4-variable endogenous
routine/reproduction share, 5-way Layer III dissociation, Brakes B1/B3/B5, and zero crusty forms-monolith imports."""
from astra_engage_iii import (
    CoverMask,
    ParticipantP3,
    PrivateTipAct,
    RootEdge,
    SomaticEnvelopeP3,
    kappa_toward,
)
from germ import digest
from um_sorok_organism.organism import ACTIONS, apply_body, conserved_motor_exercise, eligible, mature

RELATIONS = frozenset({
    'SUPPORTS',
    'SUBORDINATES',
    'COMPETES',
    'CONFLICTS_WITH',
    'INHIBITS',
    'QUARANTINES_FROM',
    'INSTRUMENTALIZES',
})

NATIVE_TO_ROOT_KIND = {
    'SUPPORTS': 'SUPPORTS',
    'SUBORDINATES': 'SUBORDINATES',
    'COMPETES': 'SUBORDINATES',
    'CONFLICTS_WITH': 'VIOLATES',
    'INHIBITS': 'VIOLATES',
    'QUARANTINES_FROM': 'QUARANTINES_FROM',
    'INSTRUMENTALIZES': 'SUBORDINATES_AS_CAPITAL',
}


def link_ref(link: dict) -> str:
    return 'link_' + digest({
        'source': link.get('source'),
        'target': link.get('target'),
        'relation': link.get('relation'),
    })[:16]


def compute_endogenous_routine_share(
    *,
    subsistence_care_burden: float = 0.55,
    hazard_volatility: float = 0.08,
    insulating_cushion: float = 0.35,
    root_collision_or_renunciation: float = 0.10,
) -> dict[str, float]:
    """Remont 6.1: derives Mode-2 routine share, warrant-crossroads share, and mundane formation floor endogenously."""
    b_sub = max(0.0, min(1.0, float(subsistence_care_burden)))
    h_vol = max(0.0, min(1.0, float(hazard_volatility)))
    c_ins = max(0.0, min(1.0, float(insulating_cushion)))
    r_col = max(0.0, min(1.0, float(root_collision_or_renunciation)))

    cushion_stabilizer = 0.34 * c_ins * (1.0 - 0.75 * h_vol)
    subsistence_anchor = 0.38 * b_sub * (1.0 - 0.55 * r_col)
    disruption_load = 0.52 * h_vol + 0.48 * r_col

    mode2_routine_share = round(
        min(0.98, max(0.12, 0.54 + cushion_stabilizer + subsistence_anchor - disruption_load)),
        4,
    )
    warrant_crossroads_share = round(1.0 - mode2_routine_share, 4)
    min_mundane_floor = round(min(0.88, max(0.15, mode2_routine_share - 0.08)), 4)
    return {
        'mode2_routine_share': mode2_routine_share,
        'warrant_crossroads_share': warrant_crossroads_share,
        'min_mundane_formation_floor': min_mundane_floor,
    }


def apply_reproduction_slack_tax(
    w: dict,
    actor: dict,
    *,
    committed_minutes: int = 0,
    insulating_cushion: float = 0.0,
) -> int:
    """Brake B1 + Remont 6.1: deducts shift, care, and continuous somatic-deficit triage tax modulated by cushion."""
    aid = actor['id']
    hh = w.get('dunya_household', {})
    free_map = hh.setdefault('free_minutes', {})
    current = int(free_map.get(aid, 0))
    body = actor.get('body', {})
    nut_def = max(0.0, 0.45 - float(body.get('nutrition', 1.0)))
    rest_def = max(0.0, 0.40 - float(body.get('rest', 1.0)))
    raw_triage = int(round((nut_def * 300.0 + rest_def * 240.0) * (1.0 - 0.65 * max(0.0, min(1.0, insulating_cushion)))))
    remaining = max(0, current - max(0, int(committed_minutes)) - raw_triage)
    free_map[aid] = remaining
    return remaining


def apply_mask_and_rumination_tax(
    somatic: SomaticEnvelopeP3,
    mask: CoverMask | None = None,
    tip_act: PrivateTipAct | None = None,
) -> dict[str, bool]:
    """Brake B3: taxes vigilance_wm and accrues allostatic_wear; fails closed to unmasked 0-call routines when WM < 0.25."""
    if mask is not None:
        somatic.vigilance_wm = round(max(0.0, somatic.vigilance_wm - 0.045), 5)
        somatic.allostatic_wear = round(min(1.0, somatic.allostatic_wear + 0.008), 5)
    if tip_act is not None and tip_act.kind == 'RUMINATION':
        somatic.vigilance_wm = round(max(0.0, somatic.vigilance_wm - 0.035), 5)
        somatic.allostatic_wear = round(min(1.0, somatic.allostatic_wear + 0.006), 5)
    allow_mask_or_rumination = somatic.vigilance_wm >= 0.25
    return {'allow_discretionary_mask_or_rumination': allow_mask_or_rumination}


def enforce_existential_and_kappa_floors(
    actor: dict,
    somatic: SomaticEnvelopeP3,
    *,
    care_periods: int | None = None,
    chronic_severe_ordeal_periods: int = 0,
) -> SomaticEnvelopeP3:
    """Brake B5: seeds childhood co_regulation baseline_human_kappa and maintains high lethal_harm_gate_floor unless eroded."""
    if care_periods is None:
        care_rows = actor.get('received_care_history', ())
        care_periods = len(care_rows) if isinstance(care_rows, (list, tuple)) else 3
    if '*' not in somatic.co_subjectivity:
        somatic.baseline_human_kappa = round(min(0.65, 0.20 + 0.05 * max(0, int(care_periods))), 4)
    erosion = 0.005 * max(0, int(chronic_severe_ordeal_periods))
    somatic.lethal_harm_gate_floor = round(max(0.10, min(0.95, 0.85 - erosion)), 4)
    return somatic


def step_layer3_and_layer5_dissociation(
    actor: dict,
    somatic: SomaticEnvelopeP3,
    *,
    active_hours_delta: float = 0.0,
    drive_attenuation_delta: float = 0.0,
    high_effort_masked_striving: bool = False,
    manic_uncoupling: bool = False,
) -> dict[str, float]:
    """Invariant I-2, U4 & Remont 6.2: 5-way dissociation using pure algebraic SomaticEnvelopeP3 membrane names."""
    somatic.continuous_active_hours = round(max(0.0, somatic.continuous_active_hours + active_hours_delta), 4)
    somatic.drive_attenuation = round(min(1.0, max(0.0, somatic.drive_attenuation + drive_attenuation_delta)), 4)

    if somatic.continuous_active_hours > 15.84:
        excess = somatic.continuous_active_hours - 15.84
        somatic.vigilance_wm = round(max(0.12, 0.80 - 0.022 * excess), 4)
        perceived_excess = min(excess, 24.0)
        somatic.metacognitive_gauge = round(max(0.42, 0.80 - 0.012 * perceived_excess), 4)
        somatic.short_burst_skill = round(max(0.72, somatic.short_burst_skill - 0.002 * active_hours_delta), 4)

    if somatic.drive_attenuation > 0.60:
        somatic.wanting = round(max(0.20, 0.80 - 0.75 * (somatic.drive_attenuation - 0.40)), 4)
    if manic_uncoupling:
        somatic.metacognitive_gauge = 0.15
        somatic.wanting = 0.96
    if high_effort_masked_striving:
        somatic.allostatic_wear = round(min(1.0, somatic.allostatic_wear + 0.025), 5)

    return {
        'wanting': somatic.wanting,
        'liking': somatic.liking,
        'vigilance_wm': somatic.vigilance_wm,
        'short_burst_skill': somatic.short_burst_skill,
        'metacognitive_gauge': somatic.metacognitive_gauge,
        'allostatic_wear': somatic.allostatic_wear,
    }


def apply_rest_or_analgesic(
    actor: dict,
    somatic: SomaticEnvelopeP3,
    *,
    kind: str = 'physiological_sleep',
) -> dict[str, float]:
    """Fix B2-d & Remont 6.2: separates restorative sleep from strain_masking knockout without medical nouns on membrane."""
    body = actor.setdefault('body', {})
    if kind == 'analgesic_or_sedative':
        somatic.strain_masking = 0.90
        body['pain'] = round(max(0.0, float(body.get('pain', 0.0)) * 0.20), 5)
        somatic.continuous_active_hours = round(somatic.continuous_active_hours + 4.0, 4)
        if somatic.continuous_active_hours > 15.84:
            somatic.vigilance_wm = round(max(0.10, somatic.vigilance_wm - 0.08), 4)
        somatic.allostatic_wear = round(min(1.0, somatic.allostatic_wear + 0.015), 5)
    else:
        somatic.strain_masking = 0.0
        somatic.continuous_active_hours = 8.0
        somatic.vigilance_wm = 0.82
        somatic.metacognitive_gauge = 0.82
        body['rest'] = round(min(1.0, float(body.get('rest', 0.5)) + 0.25), 5)
    return {
        'continuous_active_hours': somatic.continuous_active_hours,
        'vigilance_wm': somatic.vigilance_wm,
        'strain_masking': somatic.strain_masking,
        'allostatic_wear': somatic.allostatic_wear,
    }


def map_native_links_to_roots(
    actor: dict,
    p: ParticipantP3,
    form_to_center: dict[str, int],
) -> list[RootEdge]:
    """Maps bounded adult history relation rows onto GermP3.roots with zero relational_metabolism monolith import."""
    installed: list[RootEdge] = []
    for link in actor.get('links', ()):
        rel = link.get('relation', '')
        if rel not in RELATIONS and rel not in NATIVE_TO_ROOT_KIND:
            continue
        src_cid = form_to_center.get(link['source'])
        tgt_cid = form_to_center.get(link['target'])
        if src_cid is None or tgt_cid is None or src_cid == tgt_cid:
            continue
        root_kind = NATIVE_TO_ROOT_KIND.get(rel, 'SUBORDINATES')
        eid = link.get('id') or link_ref(link)
        edge = p.germ.link_centers(
            src_cid,
            tgt_cid,
            root_kind,
            len(p.log),
            mass_minutes=360,
            edge_id=f'native:{eid}',
        )
        installed.append(edge)
    return installed


__all__ = [
    'ACTIONS',
    'NATIVE_TO_ROOT_KIND',
    'RELATIONS',
    'apply_body',
    'apply_mask_and_rumination_tax',
    'apply_reproduction_slack_tax',
    'apply_rest_or_analgesic',
    'compute_endogenous_routine_share',
    'conserved_motor_exercise',
    'eligible',
    'enforce_existential_and_kappa_floors',
    'kappa_toward',
    'link_ref',
    'map_native_links_to_roots',
    'mature',
    'step_layer3_and_layer5_dissociation',
]
