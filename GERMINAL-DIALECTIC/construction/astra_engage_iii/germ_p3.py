"""GermP3: Root topology, state-modulated aperture, non-deficit vitality, multimodal strain,
two-channel normalization/radicalization drift, continuous material/reputational gravity,
ossification & critical-band hysteresis, Q_tamim Iceberg-Tip reconciliation, and CongealedWorkBond physics (Pass 3.3 Unified).

Pure structural geometry; zero world, survey, scheduler, biological/medical, ideological, or LLM imports.
"""
from dataclasses import replace
from itertools import combinations
import math
from weakref import ref

from germ import Center, Gate, Pattern, Receipt, View, Words, common, readings, separate, signature
from material import axes, field
from nucleus import History, pattern, unit
from person import Attempt

from .chronicle import record
from .types_p3 import (
    MINUTES_PER_STROKE_GAIN,
    OSSIFICATION_DU_MINUTES,
    ROOT_RELATIONS,
    CongealedWorkBond,
    ContenderAfterlife,
    MaterialGravityStepP3,
    NormalizationStateP3,
    OpenContradictionP3,
    PeriodSedimentP3,
    ProductSurface,
    RootEdge,
    SomaticEnvelopeP3,
    StrainVector,
    SubordinatedExclusion,
)


def _is_coord_marks(marks: tuple[str, ...]) -> bool:
    if len(marks) < 2:
        return False
    try:
        pts = [axes(x) for x in marks]
    except (ValueError, TypeError):
        return False
    dim = len(pts[0])
    return dim > 0 and all(len(p) == dim for p in pts)


def displacement(marks: tuple[str, ...]):
    points = [axes(x) for x in marks]
    return tuple(tuple(y - x for x, y in zip(a, b)) for a, b in zip(points, points[1:]))


def route(a):
    space = field(a.view)
    if space is None:
        return (tuple(sorted(a.motion.via)), pattern(a.words))
    steps = tuple(space.change(x, y) for x, y in zip(a.words, a.words[1:]))
    return (tuple(sorted(a.motion.via)), unit(steps))


def route_from_receipt(r):
    space = field(r.view)
    if space is None:
        return (tuple(sorted(r.motion.via)), pattern(r.issued))
    steps = tuple(space.change(x, y) for x, y in zip(r.issued, r.issued[1:]))
    return (tuple(sorted(r.motion.via)), unit(steps))


def exercised(g, ref, keys):
    return (
        ref in g.history
        and bool(g.history[ref].issued)
        and bool(keys)
        and all(k in g.centers and ref in g.centers[k].exercise for k in keys)
    )


def compute_aperture(
    somatic: SomaticEnvelopeP3,
    *,
    threat_salience: float = 0.0,
    anomie_opacity: float = 0.0,
    falsification_mass: int = 0,
    insulating_cushion: float = 0.0,
    ossification_index: float = 0.0,
) -> float:
    """Compute structural feature-apprehension aperture (U3, Law L13, Law L15, Remont 6.8 ossification narrowing)."""
    oss_damp = 1.0 - 0.45 * max(0.0, min(1.0, ossification_index))
    if insulating_cushion > 0.25 and threat_salience < 0.35:
        narrowed = max(0.50, round((somatic.aperture_baseline - 0.45 * insulating_cushion) * oss_damp, 4))
        return narrowed
    ungauged_boost = 0.55 if (somatic.metacognitive_gauge < 0.25 and somatic.wanting > 0.85) else 0.0
    salience_expansion = 0.55 * max(0.0, threat_salience) + 0.45 * max(0.0, anomie_opacity)
    damp = min(0.35, 0.03 * max(0, falsification_mass)) if ungauged_boost == 0.0 else 0.0
    widened = (somatic.aperture_baseline + ungauged_boost + max(0.0, salience_expansion - damp)) * oss_damp
    return round(min(2.50, max(0.50, widened)), 4)


def apprehend_features(
    part: Words,
    whole: Words,
    *,
    aperture: float = 1.0,
) -> tuple[Pattern, ...]:
    """At aperture == 1.0, reduces identically to astra_r102.germ.readings (U3)."""
    if not part or len(part) >= len(whole):
        return ()
    if aperture == 1.0:
        return readings(part, whole)
    if aperture < 1.0:
        visible_len = max(len(part) + 1, int(math.floor(len(whole) * aperture)))
        return readings(part, whole[:visible_len])
    exact = readings(part, whole)
    if exact:
        return exact
    n = len(part)
    min_overlap = max(1, int(math.ceil(n / aperture)))
    starts = []
    for i in range(len(whole) - n + 1):
        window = whole[i : i + n]
        overlap = sum(1 for a, b in zip(part, window) if a == b)
        if overlap >= min_overlap:
            starts.append(i)
    if not starts or len(starts) > 8:
        return ()
    out = []
    for size in range(len(starts), 0, -1):
        for positions in combinations(starts, size):
            if any(j < i + n for i, j in zip(positions, positions[1:])):
                continue
            path, k = [], 0
            for i in positions:
                path.extend(whole[k:i])
                path.append(None)
                k = i + n
            path.extend(whole[k:])
            if any(x is not None for x in path):
                out.append(tuple(path))
    return tuple(out)


def beloussov_hysteresis_gate(
    edge: RootEdge,
    load_delta: int,
    acute_shock: float = 0.0,
    *,
    quiet_decay: bool = False,
    restoring: bool = False,
    stored_shi_afterlife: int = 0,
    clinamen_u: float | None = None,
    somatic_temp: float = 0.10,
) -> bool:
    """Brake B2 + Astra directional guard + Remont 6.8/6.9: bistable hysteresis with ossified crust & critical band."""
    owner_ref = getattr(edge, '_owner', None)
    owner = owner_ref() if owner_ref is not None else None
    trace = getattr(owner, 'trace', None)
    if trace is not None and not trace.busy and owner.roots.get(edge.edge_id) is edge:
        return owner.apply_hysteresis(
            edge.edge_id, load_delta, acute_shock, quiet_decay=quiet_decay, restoring=restoring,
            stored_shi_afterlife=stored_shi_afterlife, clinamen_u=clinamen_u, somatic_temp=somatic_temp,
        )
    if quiet_decay and load_delta == 0 and acute_shock < 0.25:
        edge.accumulated_counter_load = int(edge.accumulated_counter_load * 85 // 100)
        return False
    # Further evidence in the same direction cannot undo its own consequence.
    if edge.active == restoring:
        return False
    edge.accumulated_counter_load += max(0, int(load_delta))
    base_threshold = max(edge.mass_minutes, edge.hysteretic_threshold)
    oss = max(0.0, min(1.0, edge.ossification_index))
    eff_threshold = int(round(base_threshold * (1.0 + 0.60 * oss)))
    shock_ceiling = max(0.50, 0.80 - 0.35 * oss)
    effective_shi = edge.accumulated_counter_load + int(round(0.50 * max(0, int(stored_shi_afterlife))))

    if acute_shock >= shock_ceiling or effective_shi >= eff_threshold:
        edge.active = restoring
        edge.accumulated_counter_load = 0
        return True

    shi_ratio = effective_shi / max(1, eff_threshold)
    if clinamen_u is not None and 0.90 <= shi_ratio < 1.00:
        band_pos = (shi_ratio - 0.90) / 0.10
        tip_prob = min(0.95, band_pos * (0.55 + 1.50 * max(0.02, float(somatic_temp))))
        if 0.0 <= float(clinamen_u) < tip_prob:
            edge.active = restoring
            edge.accumulated_counter_load = 0
            return True
    return False


def falsification_aperture_brake(
    g: 'GermP3',
    candidate_matches: tuple[Pattern, ...],
    *,
    anomie_opacity: float,
    receiver_crisis: float,
    insulating_cushion: float = 0.0,
) -> tuple[str, tuple[Pattern, ...]]:
    """Brake B4 + Astra pattern-correspondence requirement + Remont 6.5 cushion damping."""
    f_mass = g.falsification_mass(insulating_cushion=insulating_cushion)
    if not candidate_matches:
        return ('NO_MATCH', ())
    if f_mass >= 6:
        known_sigs = {signature(p) for c in g.centers.values() for p, _ in g.openings(c)}
        verified = tuple(m for m in candidate_matches if signature(m) in known_sigs)
        if not verified:
            return ('BRAKE_B4_REJECTED_NOISE', ())
        return ('FALSIFICATION_VERIFIED_SYNTHESIS', verified)
    if f_mass < 6 and anomie_opacity >= 0.65 and receiver_crisis >= 0.60:
        return ('DUAL_LOCK_APOPHENIC_CLOSURE', candidate_matches[:1])
    return ('BRAKE_B4_REJECTED_NOISE', ())


def kappa_toward(
    somatic: SomaticEnvelopeP3,
    target_id: str,
    target_group_cues: Words = (),
) -> float:
    """Target-indexed co-subjectivity kappa in [-1.0, 1.0] (U10, Brake B5)."""
    if target_id in somatic.co_subjectivity:
        return max(-1.0, min(1.0, float(somatic.co_subjectivity[target_id])))
    if '*' in somatic.co_subjectivity:
        return max(-1.0, min(1.0, float(somatic.co_subjectivity['*'])))
    for cue in target_group_cues:
        key = f'group:{cue}'
        if key in somatic.co_subjectivity:
            return max(-1.0, min(1.0, float(somatic.co_subjectivity[key])))
    return max(-1.0, min(1.0, float(somatic.baseline_human_kappa)))


class GermP3(History):
    def __init__(self):
        super().__init__()
        self.private_refs: set[int] = set()
        self.encounters: dict[int, dict] = {}
        self.relief: dict[int, tuple] = {}
        self.vitality_routes: dict[int, tuple[str, tuple]] = {}
        self.periods: dict[str, PeriodSedimentP3] = {}
        self.roots: dict[str, RootEdge] = {}
        self.afterlife: list[ContenderAfterlife] = []
        self.subordinated_exclusions: dict[int, list[SubordinatedExclusion]] = {}
        self.strain_records: dict[int, StrainVector] = {}
        self.prohibition_inversions: list[int] = []
        self.normalization_states: dict[str, NormalizationStateP3] = {}
        self.gravity_ledger: list[MaterialGravityStepP3] = []
        self.open_contradictions: dict[str, OpenContradictionP3] = {}
        self.work_bonds: dict[str, CongealedWorkBond] = {}
        self.exercised_fluency_bonus: dict[int, int] = {}

    def has_p3_extensions(self) -> bool:
        has_reactivated_exclusions = any(
            not e.dormant
            for rows in self.subordinated_exclusions.values()
            for e in rows
        )
        return any((
            self.encounters,
            self.relief,
            self.vitality_routes,
            self.periods,
            self.roots,
            self.afterlife,
            has_reactivated_exclusions,
            self.strain_records,
            self.prohibition_inversions,
            self.normalization_states,
            self.gravity_ledger,
            self.open_contradictions,
            self.work_bonds,
            self.exercised_fluency_bonus,
        ))

    def falsification_mass(
        self,
        *,
        insulating_cushion: float = 0.0,
        field_coupled: bool = True,
    ) -> int:
        """Remont 6.5 + Astra distinct-compared-route deduplication."""
        structural = sum(
            len(c.measurements) + len(tuple(self.openings(c)))
            for c in self.centers.values()
        )
        embodied_friction = (
            len({
                tuple(self.history[i].motion.via)
                for i, sv in self.strain_records.items()
                if sv.total_triple[1]
                and i in self.history
                and self.history[i].motion.via
                and self.history[i].motion.compared
            })
            + len(self.relief)
            + sum(1 for row in self.encounters.values() if row.get('experienced_obstruction'))
        )
        raw = structural + embodied_friction
        if not field_coupled and insulating_cushion > 0.35:
            damp = max(0.30, 1.0 - 0.70 * (insulating_cushion - 0.35))
            return int(math.floor(raw * damp))
        return raw

    def embodied_falsification_rigor(
        self,
        somatic: SomaticEnvelopeP3 | None = None,
        *,
        insulating_cushion: float = 0.0,
        base_rigor: float | None = None,
        target_group_cues: Words = (),
        field_coupled: bool | None = None,
    ) -> float:
        """Remont 6.5: field-sensitive rigor—full strength on coupled domains, cushion-narrowed on uncoupled fields."""
        if field_coupled is None:
            if target_group_cues and somatic is not None:
                field_coupled = kappa_toward(somatic, '__probe__', target_group_cues) >= 0.55
            else:
                field_coupled = insulating_cushion <= 0.40
        mass_term = min(
            1.0,
            self.falsification_mass(insulating_cushion=insulating_cushion, field_coupled=field_coupled) / 14.0,
        )
        kappa_floor = (
            max(0.0, kappa_toward(somatic, '__probe__', target_group_cues))
            if (somatic is not None and target_group_cues)
            else (max(0.0, somatic.baseline_human_kappa) if somatic is not None else 0.35)
        )
        derived = min(1.0, 0.72 * mass_term + 0.28 * kappa_floor)
        val = derived if base_rigor is None else (0.50 * float(base_rigor) + 0.50 * derived if self.centers else float(base_rigor))
        if not field_coupled and insulating_cushion > 0.40:
            val *= max(0.30, 1.0 - 0.60 * (insulating_cushion - 0.40))
        return round(min(1.0, max(0.0, val)), 4)

    def compute_tamim_quotient(
        self,
        somatic: SomaticEnvelopeP3,
        *,
        self_mask_count: int = 0,
    ) -> float:
        """Remont 6.10: Iceberg-Tip reconciliation quotient Q_tamim in [0.05, 1.0]."""
        quarantined_centers = {
            c
            for e in self.roots.values()
            if e.active and e.kind == 'QUARANTINES_FROM'
            for c in (e.source_center, e.target_center)
        }
        reconciled_mass = 180.0 * sum(
            1 for cid, c in self.centers.items() if c.exercise and cid not in quarantined_centers
        )
        occluded_mass = 0.0
        for e in self.roots.values():
            if not e.active:
                continue
            if e.kind in ('SUPPORTS', 'SUBORDINATES') and e.source_center not in quarantined_centers:
                reconciled_mass += float(e.mass_minutes) * (1.0 - 0.50 * e.ossification_index)
            elif e.kind in ('QUARANTINES_FROM', 'SUBORDINATES_AS_CAPITAL'):
                occluded_mass += float(e.mass_minutes) * 1.25
        self.sync_exclusions()
        dormant_exclusions = sum(
            1 for rows in self.subordinated_exclusions.values() for ex in rows if ex.dormant
        )
        occluded_mass += 220.0 * dormant_exclusions
        occluded_mass += 18.0 * float(self.undiscounted_afterlife_load())
        occluded_mass += 260.0 * float(max(0, self_mask_count))
        denom = reconciled_mass + occluded_mass
        base_q = (reconciled_mass / denom) if denom > 0.0 else 0.70
        mask_damp = 1.0 - 0.45 * max(0.0, min(1.0, somatic.strain_masking))
        gauge_factor = 0.55 + 0.45 * max(0.0, min(1.0, somatic.metacognitive_gauge))
        return round(min(1.0, max(0.05, base_q * mask_damp * gauge_factor)), 4)

    def accrue_sediment_ossification(self, edge: RootEdge, sed: PeriodSedimentP3) -> None:
        """Remont 6.8: repetition without cross-field interrogation + positional security-utility coupling ossifies any finite Center (including a post-victory HorizonCenter)."""
        trace = getattr(self, 'trace', None)
        if trace is not None and not trace.busy and self.roots.get(edge.edge_id) is edge:
            raise ValueError('PERIOD_INPUT_REQUIRED')
        if sed.cross_field_interrogated and sed.metabolic_mode == 'CIRCULATORY':
            melt = 0.24 * (sed.active_minutes / OSSIFICATION_DU_MINUTES)
            edge.ossification_index = round(max(0.0, edge.ossification_index - melt), 4)
            edge.uninterrogated_repetitions_min = max(0, edge.uninterrogated_repetitions_min - sed.active_minutes // 2)
            return
        stabilizing = (
            sed.gate_tightening_delta > 0
            or sed.security_utility_coupling > 0.15
            or sed.metabolic_mode == 'INSULATING_EXTRACTIVE'
        )
        if not stabilizing:
            return
        edge.uninterrogated_repetitions_min += sed.active_minutes
        if edge.uninterrogated_repetitions_min < OSSIFICATION_DU_MINUTES // 2:
            return
        du_scale = sed.active_minutes / OSSIFICATION_DU_MINUTES
        driver = (
            0.16
            + 0.48 * max(0.0, min(1.0, sed.security_utility_coupling))
            + 0.18 * min(1.0, max(0, sed.gate_tightening_delta) / 20.0)
            + (0.18 if sed.metabolic_mode == 'INSULATING_EXTRACTIVE' else 0.0)
        )
        edge.ossification_index = round(min(0.95, edge.ossification_index + du_scale * driver), 4)

    def horizon_span(self, v, prior_centers, mulched_centers=()):
        space = field(v)
        if not space and v.shape:
            return v.shape
        # Bounded routes require witnessed operations compatible with the bounds.
        spans = [self.centers[k].span for k in prior_centers if k in self.centers]
        if space:
            spans.extend(self.centers[k].span for k in mulched_centers if k in self.centers)
            spans = [
                s for s in spans if s and isinstance(s[0], tuple) and s[0]
                and all(isinstance(op, str) and space.accepts(op) for op in s[0])
            ]
            if not spans:
                raise ValueError('UNSUPPORTED_HORIZON_SPAN')
        span = spans[0] if spans else ()
        for candidate in spans[1:]:
            span = common(span, candidate) or span
        return span or (0,)

    def mint_horizon_center(
        self,
        r: Receipt,
        prior_centers: tuple[int, ...],
        source_refs: tuple[int, ...],
        *,
        mulched_centers: tuple[int, ...] = (),
        span=None,
    ) -> tuple[int, tuple[str, ...], tuple[int, ...]]:
        """Remont 6.6 & 6.10: mints finite supra-ordinate Center C_Omega, dissolves VIOLATES deadlock, and re-indexes mulched Cosmos Centers."""
        trace = getattr(self, 'trace', None)
        if trace is not None and not trace.busy:
            raise ValueError('SYNTHESIS_INPUT_REQUIRED')
        valid_priors = tuple(dict.fromkeys(c for c in prior_centers if c in self.centers))
        if span is None:
            span = self.horizon_span(r.view, valid_priors, mulched_centers)
        horizon_cid = int(r.ref)
        c_omega = Center(span, [])
        self.centers[horizon_cid] = c_omega
        for sref in source_refs:
            if sref in self.history:
                self._attach(c_omega, self.history[sref])
        self._attach(c_omega, r)

        prior_set = set(valid_priors)
        dissolved: list[str] = []
        for eid, edge in sorted(self.roots.items()):
            if (
                edge.active
                and edge.kind == 'VIOLATES'
                and edge.source_center in prior_set
                and edge.target_center in prior_set
            ):
                edge.active = False
                edge.accumulated_counter_load = 0
                dissolved.append(eid)

        prior_masses = [
            max((e.mass_minutes for e in self.active_roots_for((pc,))), default=360)
            for pc in valid_priors
        ]
        horizon_mass = max(720, (sum(prior_masses) // max(1, len(prior_masses))) + 360)
        # Note: call internal _put_root directly so @record on link_centers is not re-entered during a recorded parent op
        self._put_root(
            horizon_cid,
            horizon_cid,
            'SUPPORTS',
            r.ref,
            mass_minutes=horizon_mass,
            edge_id=f'horizon:{horizon_cid}:self_anchor',
        )
        for pc in valid_priors:
            self._put_root(
                horizon_cid,
                pc,
                'SUBORDINATES',
                r.ref,
                mass_minutes=max(540, horizon_mass // 2),
                edge_id=f'horizon:{horizon_cid}->prior:{pc}',
            )
        reindexed: list[int] = []
        for mc in dict.fromkeys(mulched_centers):
            if mc in self.centers and mc != horizon_cid and mc not in prior_set:
                self._put_root(
                    horizon_cid,
                    mc,
                    'SUPPORTS',
                    r.ref,
                    mass_minutes=max(360, horizon_mass // 3),
                    edge_id=f'cosmos:{horizon_cid}->mulched:{mc}',
                )
                reindexed.append(mc)
        vitality_tag = 'COSMOS_MULCH_RECAST_VITALITY' if reindexed else 'HORIZON_SYNTHESIS_DECOMPRESSION'
        self.vitality_routes[r.ref] = (vitality_tag, route_from_receipt(r))
        return horizon_cid, tuple(dissolved), tuple(reindexed)

    def _put_root(
        self,
        source: int,
        target: int,
        kind: str,
        origin_ref: int,
        *,
        mass_minutes: int = 180,
        hysteretic_threshold: int = 720,
        edge_id: str | None = None,
    ) -> RootEdge:
        if kind not in ROOT_RELATIONS:
            raise ValueError(f'INVALID_ROOT_RELATION:{kind}')
        eid = edge_id or f'root:{source}->{target}:{kind}:{origin_ref}'
        edge = RootEdge(
            edge_id=eid,
            source_center=int(source),
            target_center=int(target),
            kind=kind,
            origin_ref=int(origin_ref),
            mass_minutes=int(mass_minutes),
            hysteretic_threshold=int(hysteretic_threshold),
        )
        return self._bind_root(edge)

    def _bind_root(self, edge: RootEdge) -> RootEdge:
        edge._owner = ref(self)
        self.roots[edge.edge_id] = edge
        return edge

    @record
    def link_centers(
        self,
        source: int,
        target: int,
        kind: str,
        origin_ref: int,
        *,
        mass_minutes: int = 180,
        hysteretic_threshold: int = 720,
        edge_id: str | None = None,
    ) -> RootEdge:
        return self._put_root(
            source,
            target,
            kind,
            origin_ref,
            mass_minutes=mass_minutes,
            hysteretic_threshold=hysteretic_threshold,
            edge_id=edge_id,
        )

    def remove_root_edge(self, edge_id: str):
        if edge_id not in self.roots:
            raise KeyError(f'UNKNOWN_ROOT_EDGE:{edge_id}')
        saved = self.roots.pop(edge_id)

        def restore():
            self.roots[edge_id] = saved

        return restore

    def active_roots_for(
        self,
        center_ids: tuple[int, ...],
        *,
        kind: str | None = None,
    ) -> tuple[RootEdge, ...]:
        cset = set(center_ids)
        return tuple(
            e
            for _, e in sorted(self.roots.items())
            if e.active
            and (e.source_center in cset or e.target_center in cset)
            and (kind is None or e.kind == kind)
        )

    def propagate_cross_place_orientation(
        self,
        ref: int,
        active_centers: tuple[int, ...],
        threat_salience: float = 0.0,
        *,
        arousal: float = 0.80,
        sustained_load_ticks: int = 0,
    ) -> tuple[int, ...]:
        decay = min(0.65, 0.015 * max(0, sustained_load_ticks))
        effective_drive = threat_salience * arousal * (1.0 - decay)
        out = list(dict.fromkeys(active_centers))
        for _, edge in sorted(self.roots.items()):
            if not edge.active:
                continue
            if edge.kind == 'SUPPORTS' and effective_drive >= 0.45 and edge.source_center in active_centers:
                if edge.source_center in self.centers and edge.source_center not in out:
                    out.append(edge.source_center)
                if edge.target_center in self.centers and edge.target_center not in out:
                    out.append(edge.target_center)
            elif edge.kind == 'VIOLATES' and edge.source_center in active_centers:
                if edge.target_center in self.centers and edge.target_center not in out:
                    out.append(edge.target_center)
        return tuple(out)

    def detect_predatory_appropriation(
        self,
        v: View,
        via: tuple[int, ...],
        hostile_cues: Words,
    ) -> tuple[int, ...]:
        if not hostile_cues or not set(hostile_cues).intersection(v.milieu):
            return ()
        critique_edges = [
            e
            for _, e in sorted(self.roots.items())
            if e.active and e.kind == 'VIOLATES' and e.source_center in via
        ]
        support_anchors = {
            e.source_center
            for _, e in sorted(self.roots.items())
            if e.active and e.kind == 'SUPPORTS'
        } | {
            e.target_center
            for _, e in sorted(self.roots.items())
            if e.active and e.kind == 'SUPPORTS'
        }
        protected = []
        for ce in critique_edges:
            if ce.target_center in support_anchors and ce.target_center in self.centers:
                protected.append(ce.target_center)
        if not protected:
            for cid in sorted(support_anchors):
                if cid in self.centers and cid not in via:
                    protected.append(cid)
        return tuple(dict.fromkeys(protected))

    def conserve_defeated_contenders(
        self,
        ref: int,
        selected_place: str | None,
        attempts: dict[str, Attempt],
    ) -> tuple[ContenderAfterlife, ...]:
        """Remont 6.5a + Astra token-length invariance when rooted."""
        win_center = None
        if selected_place and selected_place in attempts and attempts[selected_place].motion.via:
            win_center = attempts[selected_place].motion.via[0]
        created = []
        for place, att in sorted(attempts.items()):
            if place == selected_place:
                continue
            if not att.motion.via or (not att.words and len(att.motion.contenders) <= 1):
                continue
            cid = att.motion.via[0]
            token_load = max(4, len(att.words) * 3 + len(att.motion.contenders) * 2)
            if not self.roots:
                load = token_load
            else:
                defeated_roots = self.active_roots_for((cid,))
                max_mass = max((e.mass_minutes for e in defeated_roots), default=0)
                violated_by_winner = any(
                    e.active
                    and e.kind == 'VIOLATES'
                    and e.source_center == win_center
                    and e.target_center == cid
                    for e in self.roots.values()
                )
                root_weight = max_mass // 45 + (12 if violated_by_winner else 0)
                load = 4 + root_weight
            rec = ContenderAfterlife(
                ref=ref,
                center=cid,
                place=place,
                route_sig=route(att),
                defeated_by_center=win_center,
                residual_load=int(load),
                discharged=False,
            )
            self.afterlife.append(rec)
            created.append(rec)
        return tuple(created)

    def step_normalization_drift(
        self,
        edge_id: str,
        somatic: SomaticEnvelopeP3,
        *,
        engulfment: float,
        material_cushion: float,
        vulgar_cue_overlap: float,
        structural_teleological_coherence: float = 0.0,
        orthogonal_antagonism_purism: float = 0.0,
        kin_counter_shelter: float = 0.0,
        fresh_kin_shock: float = 0.0,
        centrality_gain_rate: float = 0.0,
        access_breadth: float = 1.0,
        field_ruh_synchrony: float = 0.0,
        collective_blocked_exit: float = 0.0,
        base_rigor: float | None = None,
    ) -> NormalizationStateP3:
        """Remont 6.3 & 6.5 + Astra accumulated narrow-opening capture."""
        if edge_id not in self.roots:
            raise KeyError(f'UNKNOWN_ROOT_EDGE:{edge_id}')
        edge = self.roots[edge_id]
        state = self.normalization_states.get(edge_id)
        if state is None:
            state = NormalizationStateP3(
                edge_id=edge_id,
                oppositional_root_mass=float(edge.mass_minutes),
            )
            self.normalization_states[edge_id] = state

        rigor = self.embodied_falsification_rigor(
            somatic,
            insulating_cushion=material_cushion,
            base_rigor=base_rigor,
        )
        vulgar_bridge = max(0.0, vulgar_cue_overlap * (1.0 - 0.70 * rigor))
        teleo_bridge = (
            max(0.0, structural_teleological_coherence)
            * (0.30 + 0.70 * rigor)
            * (1.0 - 0.82 * max(0.0, min(1.0, orthogonal_antagonism_purism)))
        )

        token_slot_disgust = 0.0
        escalator_boost = 0.0
        if centrality_gain_rate > 0.0:
            if access_breadth >= 0.15:
                escalator_boost = centrality_gain_rate * (0.45 + 0.55 * access_breadth)
            elif access_breadth < 0.08:
                if kin_counter_shelter >= 0.30 or field_ruh_synchrony >= 0.40:
                    token_slot_disgust = centrality_gain_rate * (0.50 + 0.60 * max(kin_counter_shelter, field_ruh_synchrony))
                else:
                    escalator_boost = centrality_gain_rate * (1.0 - access_breadth)
                    state.dominant_habit_mass += 30 * escalator_boost
                    if state.dominant_habit_mass >= max(1.0, state.oppositional_root_mass):
                        state.posture = 'EXTRACTIVE_TOKEN_CAPTURE'
                        edge.active = False
                        return state

        eff_bridge = min(1.0, vulgar_bridge + teleo_bridge + 0.55 * escalator_boost)
        state.effective_bridge = round(eff_bridge, 4)

        if (collective_blocked_exit >= 0.50 and field_ruh_synchrony >= 0.55) or token_slot_disgust > 0.25:
            collective_gain = 75.0 * (0.50 * collective_blocked_exit + 0.50 * field_ruh_synchrony) + 95.0 * token_slot_disgust
            state.oppositional_root_mass = min(2400.0, state.oppositional_root_mass + collective_gain)
            state.dominant_habit_mass = max(0.0, state.dominant_habit_mass - 0.60 * collective_gain)
            edge.mass_minutes = int(round(state.oppositional_root_mass))
            if fresh_kin_shock >= 0.45 or collective_blocked_exit >= 0.70:
                state.posture = 'COLLECTIVE_RUPTURE'
                return state

        if fresh_kin_shock > 0.32:
            wound = fresh_kin_shock * (0.55 + 0.65 * max(kin_counter_shelter, field_ruh_synchrony))
            state.oppositional_root_mass = min(2400.0, state.oppositional_root_mass + 90.0 * wound)
            state.dominant_habit_mass = max(0.0, state.dominant_habit_mass - 105.0 * wound)
            edge.mass_minutes = int(round(state.oppositional_root_mass))
            if state.oppositional_root_mass > state.dominant_habit_mass + 160.0:
                state.posture = 'COLLECTIVE_RUPTURE' if fresh_kin_shock > 0.65 else 'MASKED_DISSENT'
                edge.active = True
                return state

        if state.posture in ('ACTIVE_OPPOSITION', 'MASKED_DISSENT', 'COLLECTIVE_RUPTURE'):
            shelter_buffer = 0.52 * max(kin_counter_shelter, 0.75 * field_ruh_synchrony)
            strain_step = max(0.0, engulfment * (0.18 + 0.16 * material_cushion + 0.15 * escalator_boost) - shelter_buffer)
            state.chronic_dissonance_strain = round(state.chronic_dissonance_strain + strain_step, 5)
            somatic.allostatic_wear = round(
                min(1.0, somatic.allostatic_wear + 0.015 * engulfment * (1.0 - 0.55 * kin_counter_shelter)),
                5,
            )
        else:
            state.chronic_dissonance_strain = round(state.chronic_dissonance_strain * 0.80, 5)

        if engulfment > 0.60 and kin_counter_shelter < 0.48 and field_ruh_synchrony < 0.48 and fresh_kin_shock < 0.20:
            state.oppositional_root_mass = max(80.0, state.oppositional_root_mass * 0.968)
        elif kin_counter_shelter >= 0.60 or field_ruh_synchrony >= 0.60:
            state.oppositional_root_mass = min(2400.0, state.oppositional_root_mass * 1.005)

        sediment_gain = (
            34.0
            * engulfment
            * (0.35 + 0.75 * material_cushion + 0.72 * eff_bridge + 0.60 * escalator_boost)
            * (1.0 - 0.50 * max(kin_counter_shelter, 0.70 * field_ruh_synchrony))
        )
        state.dominant_habit_mass = round(state.dominant_habit_mass + max(0.0, sediment_gain), 4)
        edge.mass_minutes = int(round(state.oppositional_root_mass))

        normalization_pull = (
            state.dominant_habit_mass
            + 135.0 * state.chronic_dissonance_strain * (0.30 + 0.88 * eff_bridge + 0.65 * material_cushion)
        )
        if normalization_pull >= state.oppositional_root_mass * 1.05:
            if eff_bridge >= 0.22 or material_cushion >= 0.40 or escalator_boost >= 0.15:
                state.posture = 'NORMALIZED_ACCOMMODATION'
                edge.active = False
            else:
                state.posture = 'BURNED_OUT_QUIETISM'
                edge.active = False
        elif somatic.allostatic_wear >= 0.64 and kin_counter_shelter < 0.48:
            state.posture = 'BURNED_OUT_QUIETISM'
            edge.active = False
        elif engulfment >= 0.55:
            state.posture = 'MASKED_DISSENT'
            edge.active = True
        else:
            state.posture = 'ACTIVE_OPPOSITION'
            edge.active = True
        return state

    def evaluate_material_reputational_gravity(
        self,
        center_id: int,
        ref: int,
        *,
        latent_root_strength: float,
        base_provisioning_gravity: float,
        reputational_stay_pull: float = 0.0,
        ambient_complicity_damping: float = 0.0,
        visceral_kappa_heat: float = 0.50,
        escalation_level: float = 0.0,
        patron_extraction_sensitivity: float = 0.0,
        supporter_vector_alignment: float = 0.0,
    ) -> MaterialGravityStepP3:
        """Remont 6.4 + Astra implicated-Center scoping."""
        if center_id not in self.centers:
            raise ValueError('UNKNOWN_CENTER')
        step_idx = len(self.gravity_ledger) + 1
        patron_cutoff_drag = max(0.0, (escalation_level - 0.30) * patron_extraction_sensitivity)
        alignment_boost = 0.24 * supporter_vector_alignment

        effective_root_force = (
            latent_root_strength
            * visceral_kappa_heat
            * (1.0 - 0.55 * max(0.0, min(1.0, ambient_complicity_damping)))
            + alignment_boost
        )
        effective_stay_gravity = base_provisioning_gravity + reputational_stay_pull + patron_cutoff_drag

        dripped = 0
        if effective_root_force > 0.12 and effective_root_force < effective_stay_gravity:
            dripped = max(1, int(round((effective_root_force - 0.10) * 24.0)))
            self.afterlife.append(
                ContenderAfterlife(
                    ref=ref,
                    center=center_id,
                    place='suppressed_gravity_contender',
                    route_sig=((center_id,), ()),
                    defeated_by_center=None,
                    residual_load=dripped,
                    discharged=False,
                )
            )

        stored_total = self.undiscounted_afterlife_load((center_id,))
        afterlife_pressure = (stored_total / 100.0) * (0.35 + 0.45 * max(0.0, visceral_kappa_heat - 1.0))
        net_drive = effective_root_force + afterlife_pressure - effective_stay_gravity

        if patron_extraction_sensitivity > 0.0 or supporter_vector_alignment != 0.0:
            if net_drive >= 0.0:
                outcome = 'UNFLINCHING_CONTINUATION'
            else:
                outcome = 'PATRON_MODERATED_COMPROMISE'
                if dripped == 0:
                    comp_load = max(2, int(round(abs(net_drive) * 16.0)))
                    self.afterlife.append(
                        ContenderAfterlife(
                            ref=ref,
                            center=center_id,
                            place='patron_compromise_dissonance',
                            route_sig=((center_id,), ()),
                            defeated_by_center=None,
                            residual_load=comp_load,
                            discharged=False,
                        )
                    )
                    stored_total = self.undiscounted_afterlife_load((center_id,))
        elif net_drive > 0.05 and latent_root_strength >= 0.30:
            outcome = 'MOLTEN_ROOT_RUPTURE'
            self.discharge_afterlife(fraction=1.0, targets=(center_id,))
        elif reputational_stay_pull < -0.40 and effective_stay_gravity < 0.30 and latent_root_strength < 0.30:
            outcome = 'PERFORMATIVE_LEGACY_SALVAGE'
        else:
            outcome = 'HELD_BELOW_THRESHOLD'

        rec = MaterialGravityStepP3(
            step_index=step_idx,
            effective_root_force=round(effective_root_force, 4),
            effective_stay_gravity=round(effective_stay_gravity, 4),
            dripped_afterlife_load=dripped,
            stored_afterlife_total=stored_total,
            net_rupture_drive=round(net_drive, 4),
            outcome=outcome,
        )
        self.gravity_ledger.append(rec)
        return rec

    def implicated(self, targets):
        keys = set(targets)
        return keys | {
            e.target_center
            for e in self.active_roots_for(targets, kind='SUPPORTS')
            if e.source_center in keys
        }

    def undiscounted_afterlife_load(self, targets=None) -> int:
        scope = None if targets is None else self.implicated(targets)
        return sum(
            c.residual_load
            for c in self.afterlife
            if not c.discharged and (scope is None or c.center in scope)
        )

    def is_center_iceberg_rooted(self, center_id: int, *, mass_floor: int = 540) -> bool:
        for e in self.active_roots_for((center_id,)):
            if e.kind == 'VIOLATES' or e.mass_minutes >= mass_floor:
                return True
        return False

    @record
    def apply_hysteresis(self, edge_id, load_delta, acute_shock=0.0, *, targets=None, **kwargs):
        if targets is not None:
            kwargs['stored_shi_afterlife'] = self.undiscounted_afterlife_load(targets)
        return beloussov_hysteresis_gate(self.roots[edge_id], load_delta, acute_shock, **kwargs)

    @record
    def discharge_afterlife(
        self,
        *,
        fraction: float = 1.0,
        tip_only_synthesis: bool = False,
        targets: tuple[int, ...] = (),
    ) -> int:
        if not 0.0 <= fraction <= 1.0:
            raise ValueError('INVALID_DISCHARGE_FRACTION')
        discharged_total = 0
        updated = []
        scope = self.implicated(targets)
        for rec in self.afterlife:
            if rec.discharged or rec.center not in scope:
                updated.append(rec)
                continue
            eff_frac = fraction
            if tip_only_synthesis:
                eff_frac = 0.12 if self.is_center_iceberg_rooted(rec.center) else 0.85
            if eff_frac >= 1.0:
                discharged_total += rec.residual_load
                updated.append(replace(rec, discharged=True))
            else:
                drop = int(round(rec.residual_load * eff_frac))
                rem = max(0, rec.residual_load - drop)
                discharged_total += drop
                updated.append(replace(rec, residual_load=rem, discharged=(rem == 0)))
        self.afterlife = updated
        return discharged_total

    def incorporate_body(self, r: Receipt, deficits: dict[str, int]):
        if not r.issued or not r.motion.via or not field(r.view):
            return
        for channel, low, high in r.result.changes:
            if channel in deficits and low < deficits[channel] and high > low:
                self.relief[r.ref] = (channel, route_from_receipt(r))

    def incorporate_vitality(
        self,
        r: Receipt,
        deficits: dict[str, int],
        *,
        drive_attenuation: float = 0.0,
        palliative_only: bool = False,
    ) -> str | None:
        self.incorporate_body(r, deficits)
        if r.ref in self.relief:
            return 'HOMEOSTATIC_RELIEF'
        if palliative_only:
            return 'PALLIATIVE_COMPLIANCE'
        if not r.issued or not (r.motion.via or r.motion.blocked):
            return None
        if drive_attenuation > 0.60:
            return None
        below_deficit = any(
            channel in deficits and low < deficits[channel]
            for channel, low, _ in r.result.changes
        )
        if below_deficit:
            return None
        unblocked_formerly_gated = bool(r.motion.blocked) or any(
            bool(self.centers[k].gates) for k in r.motion.via if k in self.centers
        )
        novel_or_composed = bool(r.sources) or bool(r.motion.readings) or r.motion.compared
        if unblocked_formerly_gated and novel_or_composed:
            self.vitality_routes[r.ref] = ('GENERATIVE_DECOMPRESSION', route_from_receipt(r))
            return 'GENERATIVE_DECOMPRESSION'
        return None

    def settle_strain_dynamics(
        self,
        r: Receipt,
        strain_vec: StrainVector,
        *,
        voluntary_ordeal_or_confession: bool = False,
        gauge_uncoupled: bool = False,
    ) -> dict[str, int]:
        self.strain_records[r.ref] = strain_vec
        before, peak, after = strain_vec.total_triple
        discharged = 0
        gates_added = 0
        inverted = 0
        if voluntary_ordeal_or_confession and peak > before and after < before:
            discharged = self.discharge_afterlife(fraction=1.0, targets=r.motion.via)
        elif gauge_uncoupled and strain_vec.enclosure_saturation[1] >= 12:
            self.prohibition_inversions.append(r.ref)
            inverted = 1
        elif peak > before and after >= peak:
            targets = r.motion.via or tuple(sorted(self.centers))[:1]
            for k in targets:
                if k not in self.centers:
                    continue
                c = self.centers[k]
                earlier = [self.history[i] for i in c.members if i != r.ref and i in self.history]
                prev_max = max((t.result.strain[1] for t in earlier), default=0)
                if peak > prev_max:
                    cue = separate(
                        r.view.milieu,
                        [t.view.milieu for t in earlier if not set(r.view.milieu) <= set(t.view.milieu)],
                    ) or tuple(sorted(set(r.view.milieu)))[:1]
                    if cue and not any(g.cue == cue for g in c.gates):
                        c.gates.append(Gate(r.ref, cue))
                        gates_added += 1
        return {'discharged_afterlife': discharged, 'gates_added': gates_added, 'prohibition_inverted': inverted}

    def sync_exclusions(self) -> None:
        for cid, c in self.centers.items():
            existing = {(e.cause_ref, e.cue, e.suppressed_act) for e in self.subordinated_exclusions.get(cid, ())}
            for cause_ref, cue, lost in c.exclusions:
                key = (cause_ref, tuple(cue), tuple(lost))
                if key not in existing:
                    self.subordinated_exclusions.setdefault(cid, []).append(
                        SubordinatedExclusion(
                            cause_ref=cause_ref,
                            cue=tuple(cue),
                            suppressed_act=tuple(lost),
                            holding_center=cid,
                            dormant=True,
                        )
                    )

    def is_excluded_p3(
        self,
        c: Center,
        v: View,
        act: Words,
        *,
        crisis_override: bool = False,
    ) -> bool:
        self.sync_exclusions()
        if crisis_override:
            return False
        cid = next((k for k, val in self.centers.items() if val is c), None)
        if cid is None or cid not in self.subordinated_exclusions:
            return c.excludes(v, act)
        return any(
            e.dormant and e.suppressed_act == act and set(e.cue) <= set(v.milieu)
            for e in self.subordinated_exclusions[cid]
        )

    @record
    def reactivate_subordinated_exclusion(
        self,
        center_id: int,
        act: Words,
        witness_ref: int,
    ) -> bool:
        self.sync_exclusions()
        witness = self.history.get(witness_ref)
        if (
            center_id not in self.centers
            or witness is None
            or not witness.issued
            or not witness.result.made
        ):
            return False
        changed = False
        for entry in self.subordinated_exclusions.get(center_id, ()):
            if (
                entry.suppressed_act == tuple(act)
                and entry.dormant
                and witness_ref > entry.cause_ref
                and witness.issued == tuple(act)
                and set(entry.cue) <= set(witness.view.milieu)
            ):
                entry.dormant = False
                entry.reactivated_ref = int(witness_ref)
                changed = True
        if changed:
            c = self.centers[center_id]
            released = {
                (e.cause_ref, e.cue, e.suppressed_act)
                for e in self.subordinated_exclusions[center_id]
                if not e.dormant
            }
            c.exclusions = [row for row in c.exclusions if row not in released]
        return changed

    def attach_coaction(
        self,
        center_id: int,
        r: Receipt,
        somatic: SomaticEnvelopeP3,
        co_actor_id: str,
        *,
        target_group_cues: Words = (),
    ) -> bool:
        if center_id not in self.centers:
            return False
        quarantined = any(
            e.active
            and e.kind == 'QUARANTINES_FROM'
            and (e.source_center == center_id or e.target_center == center_id)
            for e in self.roots.values()
        )
        if quarantined:
            return False
        if kappa_toward(somatic, co_actor_id, target_group_cues) <= 0.0:
            return False
        self._attach(self.centers[center_id], r)
        return True

    def classify_metabolic_direction(
        self,
        r: Receipt,
        somatic: SomaticEnvelopeP3,
        *,
        target_actor_id: str | None = None,
        target_group_cues: Words = (),
    ) -> str:
        if target_actor_id is not None and kappa_toward(somatic, target_actor_id, target_group_cues) == 0.0:
            return 'ZERO_MUTUALITY_OBJECTIFICATION'
        via_set = set(r.motion.via)
        if any(
            e.active and e.kind == 'SUBORDINATES_AS_CAPITAL' and e.source_center in via_set
            for e in self.roots.values()
        ):
            return 'INSULATING_EXTRACTIVE'
        return 'CIRCULATORY'

    def perception(self, ref: int):
        row = self.encounters.get(ref)
        r = self.history.get(ref)
        if not r or not row or not row.get('observed') or len(r.view.beside) < 2:
            return None
        marks = r.view.beside
        if _is_coord_marks(marks):
            return row['observed'], ('bounds', unit(displacement(marks)))
        space = field(r.view)
        if space is not None:
            steps = tuple(space.change(x, y) for x, y in zip(marks, marks[1:]))
            if steps and all(steps):
                return row['observed'], ('links', unit(steps))
        return row['observed'], ('pattern', pattern(marks))

    def perception_from_surface(self, ps: ProductSurface):
        marks = ps.marks
        if len(marks) < 2:
            return None
        if _is_coord_marks(marks):
            return ('bounds', unit(displacement(marks)))
        return ('pattern', pattern(marks))

    def power(self, via, target):
        base = max(
            (
                len(a)
                for k in via
                if k in self.centers
                for i in self.centers[k].exercise
                if i not in self.private_refs
                and (a := self.history[i].issued)
                and target[: len(a)] == a
            ),
            default=0,
        )
        fluency_gain = max((self.exercised_fluency_bonus.get(k, 0) for k in via), default=0) if base > 0 else 0
        if base <= 0 or not self.periods:
            return min(len(target), base + fluency_gain) if base > 0 else base
        best_gain = 0
        for k in via:
            if k not in self.centers:
                continue
            c = self.centers[k]
            minutes_by_anchor: dict[int, int] = {}
            for sed in self.periods.values():
                if sed.center != k or sed.active_minutes <= 0:
                    continue
                if sed.anchor_ref not in c.exercise or sed.anchor_ref not in self.history:
                    continue
                issued = self.history[sed.anchor_ref].issued
                if not issued or target[: len(issued)] != issued:
                    continue
                minutes_by_anchor[sed.anchor_ref] = (
                    minutes_by_anchor.get(sed.anchor_ref, 0) + sed.active_minutes
                )
            for total_mins in minutes_by_anchor.values():
                gain = total_mins // MINUTES_PER_STROKE_GAIN
                if gain > best_gain:
                    best_gain = gain
        return min(len(target), base + best_gain + fluency_gain)
