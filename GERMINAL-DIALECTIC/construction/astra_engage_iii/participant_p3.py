"""ParticipantP3: Chronicle-persisted causal operations, U2 materially-scaled private Tip->Germ re-entry,
U5 dispositional PeriodSedimentP3 & security-utility ossification, U6 public & self-tip CoverMask,
HorizonCenter genesis, Q_tamim open-contradiction mulching, CongealedWorkBond physics,
and constrained sequence mediation (Pass 3.3 Unified).

Strict superset of astra_reopen.Participant and astra_engage_ii.Participant.
Zero world, household, survey, scheduler, biological/medical, ideological, or LLM imports.
"""
from copy import deepcopy
from dataclasses import asdict, replace

from germ import Gate, Motion, Receipt, Result, View, Words, digest, signature
from nucleus import Participant as Graduated
from person import Attempt

from .chronicle import Chronicle, record
from .germ_p3 import (
    GermP3,
    compute_aperture,
    exercised,
    kappa_toward,
    route,
)
from .ruh_p3 import RuhP3, _coerce_product_surface
from .types_p3 import (
    BifurcationResolutionP3,
    CongealedWorkBond,
    ConstrainedMediationReceiptP3,
    ContenderAfterlife,
    CoverMask,
    DecisionP3,
    EmbodiedSharingReceiptP3,
    HorizonSynthesisReceiptP3,
    MaterialGravityStepP3,
    NormalizationStateP3,
    OpenContradictionP3,
    PeriodSedimentP3,
    PrivateTipAct,
    RootEdge,
    ScaffoldedAchievementReceiptP3,
    SituationP3,
    SomaticEnvelopeP3,
    StrainVector,
)


def view_of(x) -> View:
    if isinstance(x, View):
        return x
    return View(**{k: tuple(v) if isinstance(v, list) else v for k, v in x.items()})


class ParticipantP3(Graduated):
    def __init__(self):
        self.germ = GermP3()
        self.ruh = RuhP3()
        self.log: list[dict] = []
        self.periods_log: list[dict] = []
        self.cover_log: list[dict] = []
        self.sharing_log: list[dict] = []
        self.horizon_log: list[dict] = []
        self.scaffolding_log: list[dict] = []
        self.mediation_log: list[dict] = []
        self._sediment_oss_snapshots: dict[str, dict[str, tuple[float, int]]] = {}
        self.private_tip_refs = self.germ.private_refs
        self.somatic = SomaticEnvelopeP3()
        self.trace = self.germ.trace = Chronicle(self)

    def tamim_quotient(self) -> float:
        self_masks = sum(1 for row in self.cover_log if row.get('self_directed'))
        return self.germ.compute_tamim_quotient(self.somatic, self_mask_count=self_masks)

    def self_closeted_centers(self) -> frozenset[int]:
        closeted: set[int] = set()
        for row in self.cover_log:
            if row.get('self_directed') and row.get('endorsed_center') is not None:
                cid = int(row['endorsed_center'])
                edge = self.germ.roots.get(row.get('quarantine_edge_id'))
                if edge and edge.active and edge.kind == 'QUARANTINES_FROM' and edge.target_center == cid:
                    closeted.add(cid)
        return frozenset(closeted)

    def self_closeted_refs(self) -> frozenset[int]:
        return frozenset(
            ref for cid in self.self_closeted_centers()
            if cid in self.germ.centers for ref in self.germ.centers[cid].members
        )

    def self_hidden(self, r: Receipt) -> bool:
        return bool(
            self.self_closeted_centers().intersection((*r.motion.via, *r.motion.blocked))
            or r.ref in self.self_closeted_refs()
        )

    def prepare(
        self,
        v: View,
        proposal: dict | None = None,
        *,
        aperture: float = 1.0,
        hostile_cues: Words = (),
        threat_salience: float = 0.0,
        crisis_override: bool = False,
    ) -> Attempt:
        if proposal is not None:
            if not self.germ.roots and not self.germ.afterlife and not self.private_tip_refs:
                return super().prepare(v, proposal)
            return self._compose_p3(v, proposal)
        if aperture == 1.0 and not hostile_cues and threat_salience == 0.0 and not crisis_override:
            return super().prepare(v, None)
        m = self.ruh.solicit_with_aperture(
            self.germ,
            v,
            aperture=aperture,
            hostile_cues=hostile_cues,
            threat_salience=threat_salience,
            sustained_load_ticks=self.somatic.sustained_load_ticks,
            crisis_override=crisis_override,
        )
        if m.via:
            blocked = tuple(k for k in self.germ.routes(v) if k not in m.via)
            if blocked and not m.blocked:
                m = replace(m, blocked=blocked)
        return Attempt(v, m, self.germ.perform(m, v))

    def engage(
        self,
        situation: SituationP3,
        *,
        somatic: SomaticEnvelopeP3 | None = None,
        anomie_opacity: float = 0.0,
        insulating_cushion: float = 0.0,
        hostile_cues: Words = (),
    ) -> DecisionP3:
        env = somatic or self.somatic
        threat_sal = 0.75 if situation.threat_cues else situation.world_hazard
        aperture = (
            compute_aperture(
                env,
                threat_salience=threat_sal,
                anomie_opacity=anomie_opacity,
                falsification_mass=self.germ.falsification_mass(insulating_cushion=insulating_cushion),
                insulating_cushion=insulating_cushion,
            )
            if (threat_sal > 0.0 or anomie_opacity > 0.0 or insulating_cushion > 0.0 or env.metacognitive_gauge < 0.25)
            else 1.0
        )
        crisis_override = bool(situation.threat_cues and threat_sal >= 0.55)
        attempts = {
            v.place: self.prepare(
                v,
                aperture=aperture,
                hostile_cues=hostile_cues,
                threat_salience=threat_sal,
                crisis_override=crisis_override,
            )
            for v in situation.surfaces
        }
        if len(attempts) != len(situation.surfaces):
            raise ValueError('DUPLICATE_PLACE')
        for place, levels, thresholds in situation.somatic:
            if not self.maintenance(attempts[place].view, levels, thresholds):
                del attempts[place]
        return self.ruh.engage(
            self.germ,
            attempts,
            situation.products,
            situation=situation,
            somatic=env,
            aperture=aperture,
        )

    def maintenance(self, view: View, levels: dict, thresholds: dict) -> Attempt | None:
        a = self.prepare(view)
        if not a.words or not a.motion.via or len(a.motion.contenders) > 1:
            return None
        for i, (channel, power) in self.germ.relief.items():
            if (
                channel in thresholds
                and levels[channel] < thresholds[channel]
                and power == route(a)
                and exercised(self.germ, i, power[0])
                and any(
                    k == channel and lo < thresholds[k] and hi > lo
                    for k, lo, hi in self.germ.history[i].result.changes
                )
            ):
                return a
        return None

    @staticmethod
    def room_of(row):
        return SituationP3(
            surfaces=tuple(map(view_of, row['available'])),
            products=tuple(
                ps
                for raw in row.get('products', ())
                if (ps := _coerce_product_surface(raw)) is not None
            ),
            somatic=tuple(row.get('somatic', ())),
            world_hazard=float(row.get('world_hazard', 0.0)),
            threat_cues=tuple(row.get('threat_cues', ())),
            communal_synchrony=float(row.get('communal_synchrony', 0.0)),
        )

    def verify_settle_selection(self, decision: DecisionP3, attempt: Attempt) -> None:
        place = attempt.view.place
        if place not in decision.attempts:
            raise ValueError('UNAVAILABLE_SETTLE_PLACE')
        if attempt.proposal is None:
            if decision.selected != place or decision.attempts[place] != attempt:
                raise ValueError('UNSELECTED_OR_UNREPLAYABLE_LOCAL_ATTEMPT')
        else:
            if decision.selected != place or attempt != self.prepare(attempt.view, attempt.proposal):
                raise ValueError('PROPOSAL_OVERRIDES_DETERMINED_SELECTION')

    @record
    def settle(
        self,
        attempt: Attempt,
        result: Result,
        *,
        episode: dict | None = None,
        decision: DecisionP3 | None = None,
        strain_vec: StrainVector | None = None,
        voluntary_ordeal_or_confession: bool = False,
        co_actor_id: str | None = None,
    ) -> Receipt:
        row = deepcopy(episode)
        replayed_decision = decision
        if row and 'available' in row:
            replayed_decision = self.engage(self.room_of(row))
            if decision is not None and digest(asdict(decision)) != digest(asdict(replayed_decision)):
                raise ValueError('STALE_SELECTION')
            self.verify_settle_selection(replayed_decision, attempt)
        elif decision is not None:
            self.verify_settle_selection(decision, attempt)

        r = super().settle(attempt, result)
        if replayed_decision is not None:
            self.germ.conserve_defeated_contenders(r.ref, attempt.view.place, replayed_decision.attempts)
        if strain_vec is not None:
            self.germ.settle_strain_dynamics(
                r,
                strain_vec,
                voluntary_ordeal_or_confession=voluntary_ordeal_or_confession,
                gauge_uncoupled=(self.somatic.metacognitive_gauge < 0.25),
            )
        if co_actor_id is not None and r.motion.via:
            for cid in r.motion.via:
                self.germ.attach_coaction(cid, r, self.somatic, co_actor_id)
        if row:
            self.log[-1]['episode'] = deepcopy(row)
            self.germ.encounters[r.ref] = row
            self.germ.incorporate_vitality(
                r,
                row.get('thresholds', {}),
                drive_attenuation=self.somatic.drive_attenuation,
                palliative_only=bool(row.get('palliative_only', False)),
            )
            projected = (
                dict(row, available=replayed_decision.attempts)
                if ('available' in row and replayed_decision is not None)
                else row
            )
            self.ruh.receive_episode(self.germ, r, projected)
        return r

    def _slices_cross_era(
        self,
        r: Receipt,
        *,
        max_local: int = 3,
        max_cross_era: int = 2,
    ) -> dict | None:
        if self.self_hidden(r):
            return None
        base = self._slices(r)
        g = self.germ
        if not g.roots and len(g.centers) <= 1:
            return base
        closeted = self.self_closeted_centers()
        closeted_refs = self.self_closeted_refs()
        active_keys = (
            set(r.motion.via)
            | set(r.motion.blocked)
            | {k for k, c in g.centers.items() if r.ref in c.exercise}
        ) - closeted
        linked_centers = {
            e.target_center if e.source_center in active_keys else e.source_center
            for e in g.active_roots_for(tuple(active_keys))
            if e.kind != 'QUARANTINES_FROM'
        } - closeted
        known_sigs = {
            signature(p)
            for k in active_keys
            if k in g.centers
            for p, _ in g.openings(g.centers[k])
        }
        extra_refs: list[int] = []
        for cid, c in sorted(g.centers.items()):
            if cid in active_keys or cid in closeted:
                continue
            sig_match = bool(known_sigs) and any(signature(p) in known_sigs for p, _ in g.openings(c))
            if cid in linked_centers or sig_match:
                for ref in reversed(c.exercise):
                    if ref not in closeted_refs and g.history[ref].issued and ref not in extra_refs:
                        extra_refs.append(ref)
                        break
        if base is None:
            if not extra_refs or not (r.issued or r.view.matter):
                return None
            lead = r.issued or r.view.matter
            sources = [dict(ref=r.ref, marks=list(lead), receipt=digest(asdict(r)))][:max_local]
        else:
            sources = [s for s in base['sources'] if s['ref'] not in closeted_refs][:max_local]
            if any(s['ref'] in closeted_refs for s in base['sources']):
                base = dict(base, spans=[])
        existing_refs = {s['ref'] for s in sources}
        added = 0
        for ref in extra_refs:
            if added >= max_cross_era:
                break
            if ref in existing_refs:
                continue
            p = g.history[ref]
            sources.append(dict(ref=ref, marks=list(p.issued), receipt=digest(asdict(p))))
            existing_refs.add(ref)
            added += 1
        if len(sources) <= 1:
            return base if not closeted else (dict(base, sources=sources) if base else None)
        if base is None:
            return dict(at=r.ref, sources=sources, target=list(r.motion.target), spans=[])
        return dict(base, sources=sources)

    def packet(self):
        packet = super().packet()
        if packet and self.self_closeted_centers():
            if self.self_hidden(self.germ.history[packet['at']]):
                return None
            hidden = self.self_closeted_refs()
            if any(s['ref'] in hidden for s in packet['sources']):
                return None
        return packet

    def packet_p3(
        self,
        *,
        residual_afterlife_threshold: int = 12,
        rehearsal_open: bool = False,
    ) -> dict | None:
        if self.somatic.vigilance_wm < 0.25:
            return None
        standard = self.packet()
        if standard is not None:
            cross = self._slices_cross_era(self.germ.history[len(self.germ.history)])
            if cross and len(cross['sources']) > len(standard.get('sources', ())):
                standard = dict(standard, sources=cross['sources'])
            return standard
        g = self.germ
        if not g.history:
            return None
        if not (rehearsal_open or g.undiscounted_afterlife_load() >= residual_afterlife_threshold):
            return None
        r = g.history[len(g.history)]
        if self.self_hidden(r):
            return None
        pkt = self._slices_cross_era(r) or dict(at=r.ref, sources=[], target=list(r.motion.target))
        if not pkt['sources'] and (r.issued or r.view.matter):
            marks = r.issued or r.view.matter
            pkt['sources'] = [dict(ref=r.ref, marks=list(marks), receipt=digest(asdict(r)))]
        pkt.update(
            receipt=digest(asdict(r)),
            changes=[list(row) for row in r.result.changes],
            contenders=[list(a) for a in r.motion.contenders],
            practical_options=self._options(r),
            afterlife_load=g.undiscounted_afterlife_load(),
        )
        return pkt

    def _compose_p3(self, v: View, proposal: dict) -> Attempt:
        std_pkt = self.packet()
        if std_pkt is not None and proposal.get('packet') == digest(std_pkt):
            return self._compose(v, proposal)
        packet = self.packet_p3(rehearsal_open=True)
        if not packet or type(proposal) is not dict or proposal.get('packet') != digest(packet):
            raise ValueError('unavailable or stale packet')
        if set(proposal) == {'packet', 'practical_option_id', 'course_orientation'}:
            return self._orient(v, packet, proposal)
        is_horizon = bool(proposal.get('horizon_synthesis', False))
        allowed_keys = {'packet', 'take', 'horizon_synthesis'} if 'horizon_synthesis' in proposal else {'packet', 'take'}
        if set(proposal) != allowed_keys:
            raise ValueError('invalid proposal fields')
        take = proposal['take']
        if type(take) is not list or not 2 <= len(take) <= 3:
            raise ValueError('arity')
        bank = {s['ref']: s['marks'] for s in packet['sources']}
        refs, out = [], []
        for step in take:
            if type(step) is not list or len(step) != 3 or any(type(x) is not int for x in step):
                raise ValueError('slice')
            ref, a, b = step
            if ref not in bank or ref in refs or not 0 <= a < b <= len(bank[ref]):
                raise ValueError('unavailable interval')
            refs.append(ref)
            out.extend(bank[ref][a:b])
        if packet['at'] not in refs or len(out) > 48:
            raise ValueError('scope')
        g = self.germ
        keys = tuple(
            k
            for k in g.register(v)
            if any(i in g.centers[k].exercise for i in refs)
        )
        if keys:
            m = Motion(tuple(out), keys, tuple(refs), effort=v.unit or 1)
            return Attempt(v, m, tuple(out), deepcopy(proposal), tuple(refs))
        if is_horizon:
            m = Motion(tuple(out), (), tuple(refs), effort=v.unit or 1, compared=True, contenders=(tuple(out),))
            return Attempt(v, m, tuple(out), deepcopy(proposal), tuple(refs))
        raise ValueError('blocked')

    @record
    def reenter_private_tip(
        self,
        act: PrivateTipAct,
        strain_vec: StrainVector,
        somatic_changes: tuple[tuple[str, int, int], ...] = (),
        *,
        material_incentive_gain: float = 0.0,
    ) -> Receipt:
        """U2 + Astra grounding guard + Remont 6.5c."""
        if act.kind not in ('REHEARSAL', 'SYMBOLIC_SYNTHESIS', 'RUMINATION', 'SELF_PERSUASION'):
            raise ValueError(f'INVALID_PRIVATE_TIP_KIND:{act.kind}')
        if self.somatic.vigilance_wm < 0.25:
            raise ValueError('INSUFFICIENT_WM_FOR_PRIVATE_TIP')
        for sref in act.source_refs:
            if sref not in self.germ.history:
                raise ValueError(f'UNGROUNDED_PRIVATE_SOURCE:{sref}')
        if (self.self_closeted_centers().intersection(act.target_centers)
                or self.self_closeted_refs().intersection(act.source_refs)):
            raise ValueError('UNAVAILABLE_PRIVATE_SOURCE')
        valid_centers = tuple(c for c in act.target_centers if c in self.germ.centers)
        if (
            not act.source_refs
            or not act.composed_words
            or not valid_centers
            or len(valid_centers) != len(act.target_centers)
            or any(not set(act.source_refs).intersection(self.germ.centers[c].members) for c in valid_centers)
        ):
            raise ValueError('UNBOUND_PRIVATE_ACTIVITY')
        v = View(
            (),
            (),
            tuple(act.milieu) + (f'private_tip:{act.kind.lower()}',),
            f'{act.place}:private_tip',
            matter=tuple(act.composed_words),
        )
        m = Motion(
            target=tuple(act.composed_words),
            via=valid_centers,
            parents=tuple(act.source_refs),
            effort=1,
            compared=True,
            contenders=(tuple(act.composed_words),),
        )
        att = Attempt(v, m, tuple(act.composed_words), None, tuple(act.source_refs))
        res = Result(True, strain_vec.total_triple, (), somatic_changes)
        r = super().settle(att, res)
        self.private_tip_refs.add(r.ref)
        self.germ.strain_records[r.ref] = strain_vec
        embodied_stake = bool(somatic_changes) or strain_vec.total_triple[1] > 0
        if act.kind == 'RUMINATION':
            self.somatic.vigilance_wm = round(max(0.0, self.somatic.vigilance_wm - 0.035), 5)
            self.somatic.allostatic_wear = round(min(1.0, self.somatic.allostatic_wear + 0.006), 5)
        elif act.kind == 'SYMBOLIC_SYNTHESIS':
            if embodied_stake:
                self.germ.discharge_afterlife(fraction=0.65, targets=valid_centers)
            else:
                self.germ.discharge_afterlife(tip_only_synthesis=True, targets=valid_centers)
        elif act.kind == 'SELF_PERSUASION' and len(valid_centers) >= 2:
            persuasion_mass = int(round(180 + 360 * max(0.0, min(1.0, material_incentive_gain)) + (120 if embodied_stake else 0)))
            self.germ._put_root(
                valid_centers[0],
                valid_centers[1],
                'SUBORDINATES_AS_CAPITAL',
                r.ref,
                mass_minutes=persuasion_mass,
            )
        self.log[-1]['private_tip'] = asdict(act)
        return r

    @record
    def settle_embodied_solidarity_sharing(
        self,
        center_id: int,
        co_actor_id: str,
        *,
        place: str,
        shared_words: Words,
        reserve_before: float,
        shared_delta: float,
        insulating_cushion_before: float = 0.50,
    ) -> EmbodiedSharingReceiptP3:
        """Remont 6.5b + Astra noun-free View & scoped discharge."""
        if center_id not in self.germ.centers:
            raise KeyError(f'UNKNOWN_CENTER:{center_id}')
        if shared_delta <= 0.0 or reserve_before <= 0.0 or shared_delta > reserve_before:
            raise ValueError('INVALID_SCARCE_SHARING_DELTA')
        reserve_after = max(0.0, reserve_before - shared_delta)
        share_ratio = shared_delta / reserve_before
        scarcity_mult = round(1.0 + 3.0 * (1.0 - min(1.0, reserve_before)), 4)
        forged_mass = max(60, int(round(260.0 * share_ratio * scarcity_mult)))
        kappa_gain = round(min(0.55, 0.14 * share_ratio * scarcity_mult), 4)
        cur_kappa = kappa_toward(self.somatic, co_actor_id)
        new_kappa = round(min(0.98, max(0.05, cur_kappa) + kappa_gain), 4)
        self.somatic.co_subjectivity[co_actor_id] = new_kappa
        cushion_after = round(max(0.0, insulating_cushion_before - 0.75 * share_ratio * (1.0 - 0.3 * reserve_before)), 4)

        lo = int(round(reserve_after * 1000))
        hi = int(round(reserve_before * 1000))
        v = View((), (), (co_actor_id,), place, matter=tuple(shared_words))
        m = Motion(tuple(shared_words), (center_id,), (), effort=1)
        att = Attempt(v, m, tuple(shared_words))
        r = super().settle(att, Result(True, (4, int(round(10 * share_ratio)), 2), (), (('reserve', hi, lo),)))
        self.germ.attach_coaction(center_id, r, self.somatic, co_actor_id)

        support_edges = [
            e
            for e in self.germ.roots.values()
            if e.active and e.kind == 'SUPPORTS' and (e.source_center == center_id or e.target_center == center_id)
        ]
        if support_edges:
            for e in support_edges:
                e.mass_minutes += forged_mass
                e.ossification_index = round(max(0.0, e.ossification_index - 0.30 * share_ratio), 4)
        else:
            self.germ._put_root(center_id, center_id, 'SUPPORTS', r.ref, mass_minutes=180 + forged_mass)

        self.germ.discharge_afterlife(fraction=min(1.0, 0.40 + 0.50 * share_ratio), targets=(center_id,))
        rec = EmbodiedSharingReceiptP3(
            ref=r.ref,
            co_actor_id=co_actor_id,
            center_id=center_id,
            reserve_before=round(reserve_before, 4),
            shared_delta=round(shared_delta, 4),
            scarcity_multiplier=scarcity_mult,
            root_mass_forged=forged_mass,
            kappa_after=new_kappa,
            cushion_after=cushion_after,
        )
        self.sharing_log.append(asdict(rec))
        return rec

    @record
    def synthesize_horizon_center(
        self,
        v: View,
        *,
        prior_centers: tuple[int, ...],
        source_refs: tuple[int, ...],
        composed_words: Words,
        strain_vec: StrainVector | None = None,
        mulched_centers: tuple[int, ...] = (),
        metabolic_mode: str = 'CIRCULATORY',
        anomie_opacity: float = 0.0,
        receiver_crisis: float = 0.0,
    ) -> HorizonSynthesisReceiptP3:
        """Remont 6.6 + 5-way anti-apophenic / anti-extractive gating + CongealedWorkBond enthusiasm."""
        if len(prior_centers) < 2 or len(set(prior_centers)) < 2:
            raise ValueError('HORIZON_SYNTHESIS_REQUIRES_AT_LEAST_TWO_PRIORS')
        if not composed_words:
            raise ValueError('EMPTY_HORIZON_COMPOSITION')
        for pc in prior_centers:
            if pc not in self.germ.centers or not self.germ.centers[pc].exercise:
                raise ValueError(f'UNEXERCISED_HORIZON_PRIOR:{pc}')
        for sref in source_refs:
            if sref not in self.germ.history:
                raise ValueError(f'UNGROUNDED_HORIZON_SOURCE:{sref}')
        # Anti-extractive & anti-apophenic false-synthesis gate:
        if metabolic_mode != 'CIRCULATORY':
            raise ValueError('EXTRACTIVE_PSEUDO_SYNTHESIS_REJECTED')
        prior_set = set(prior_centers)
        if any(
            e.active and e.kind == 'SUBORDINATES_AS_CAPITAL' and e.source_center in prior_set and e.target_center in prior_set
            for e in self.germ.roots.values()
        ):
            raise ValueError('CAPITAL_SUBORDINATION_BLOCKS_HORIZON_SYNTHESIS')
        if self.germ.falsification_mass() < 6 and anomie_opacity >= 0.65 and receiver_crisis >= 0.60 and len(mulched_centers) < 2:
            raise ValueError('APOPHENIC_CLOSURE_REJECTED_BY_BRAKE_B4')

        span = self.germ.horizon_span(v, prior_centers, mulched_centers)
        m = Motion(
            target=tuple(composed_words),
            via=(),
            parents=tuple(source_refs),
            effort=max(1, v.unit or 1),
            compared=True,
            contenders=(tuple(composed_words),),
        )
        att = Attempt(v, m, tuple(composed_words), None, tuple(source_refs))
        sv = strain_vec or StrainVector(moral_betrayal=(18, 22, 2))
        r = super().settle(att, Result(True, sv.total_triple))
        self.germ.strain_records[r.ref] = sv
        horizon_cid, dissolved, reindexed = self.germ.mint_horizon_center(
            r,
            tuple(prior_centers),
            tuple(source_refs),
            mulched_centers=tuple(mulched_centers),
            span=span,
        )
        discharged = self.germ.discharge_afterlife(
            fraction=1.0,
            targets=(*prior_centers, *mulched_centers, horizon_cid),
        )
        self.somatic.wanting = round(min(0.98, max(self.somatic.wanting, 0.90)), 4)
        # Self-forged / mulched mediating synthesis automatically binds high-endorsement congealed work vitality!
        bond_id = f'horizon_bond:{horizon_cid}'
        effort_est = 360 + 120 * len(reindexed)
        self.germ.work_bonds[bond_id] = CongealedWorkBond(
            bond_id=bond_id,
            origin_ref=r.ref,
            center_id=horizon_cid,
            product_sig=tuple(composed_words),
            invested_effort_minutes=effort_est,
            endorsement_share=0.95,
            co_producers=(),
            vitality_charge=round(min(1.0, 0.55 + 0.12 * len(reindexed)), 4),
            expropriated=False,
        )
        rec = HorizonSynthesisReceiptP3(
            ref=r.ref,
            horizon_center_id=horizon_cid,
            finite_prior_centers=tuple(prior_centers),
            dissolved_violates_edges=dissolved,
            discharged_afterlife=discharged,
            composed_words=tuple(composed_words),
            source_refs=tuple(source_refs),
            reindexed_cosmos_centers=reindexed,
        )
        self.log[-1]['horizon_synthesis'] = asdict(rec)
        self.horizon_log.append(asdict(rec))
        return rec

    @record
    def resolve_crossroads(
        self,
        situation: SituationP3,
        *,
        clinamen_u: float | None = None,
        horizon_words: Words | None = None,
    ) -> tuple[DecisionP3, BifurcationResolutionP3, HorizonSynthesisReceiptP3 | None]:
        """Remont 6.6 & 6.7: engages situation and routes unresolved ties through the 3-Regime Bifurcation Engine."""
        dec = self.engage(situation)
        if dec.selected is not None:
            bif = BifurcationResolutionP3('DETERMINED_SINGLE', dec.selected, False, None, False, False)
            return replace(dec, bifurcation=bif), bif, None
        live = {k: a for k, a in dec.attempts.items() if a.motion.via or a.words or len(a.motion.contenders) > 1}
        if not live:
            live = dec.attempts
        bif = self.ruh.classify_bifurcation_regime(
            self.germ,
            live,
            situation,
            self.somatic,
            clinamen_u=clinamen_u,
        )
        if bif.warrant_horizon_synthesis and horizon_words and len(bif.colliding_centers) >= 2:
            c1, c2 = bif.colliding_centers[:2]
            srefs = tuple(
                self.germ.centers[cid].exercise[-1]
                for cid in (c1, c2)
                if cid in self.germ.centers and self.germ.centers[cid].exercise
            )
            v_hor = situation.surfaces[0] if situation.surfaces else View((), (), ('horizon_synthesis',), 'horizon_site')
            h_rec = self.synthesize_horizon_center(
                v_hor,
                prior_centers=(c1, c2),
                source_refs=srefs,
                composed_words=horizon_words,
            )
            return replace(dec, grounds='horizon_synthesis', warrant_packet=True, bifurcation=bif), bif, h_rec
        return replace(dec, selected=bif.selected_place, bifurcation=bif), bif, None

    @record
    def hold_open_contradiction(
        self,
        contradiction_id: str,
        center_a: int,
        center_b: int,
        *,
        internal_sanction_threat: float = 0.0,
        material_incentive_gain: float = 0.0,
    ) -> OpenContradictionP3:
        """Remont 6.10: routes live collision via Q_tamim into open germinating hold vs. self-closeting / compartmentalization / self-persuasion."""
        if center_a not in self.germ.centers or center_b not in self.germ.centers or center_a == center_b:
            raise ValueError('INVALID_CONTRADICTION_CENTERS')
        if contradiction_id in self.germ.open_contradictions:
            raise ValueError('DUPLICATE_CONTRADICTION')
        q_tamim = self.tamim_quotient()
        ref = len(self.germ.history)
        if q_tamim >= 0.52:
            disp = 'HELD_OPEN_GERMINATING'
            diss_load = round(max(4.0, 18.0 * (1.0 - 0.55 * q_tamim)), 4)
        elif internal_sanction_threat >= 0.55:
            disp = 'SELF_CLOSETED_MASKED'
            diss_load = round(26.0 * (1.0 - 0.40 * q_tamim), 4)
            self.germ._put_root(
                center_a,
                center_b,
                'QUARANTINES_FROM',
                ref,
                mass_minutes=540,
                edge_id=f'self_closet:{contradiction_id}:{center_a}->{center_b}',
            )
            if self.germ.centers[center_b].exercise:
                src_ref = self.germ.centers[center_b].exercise[-1]
                src_att = self.prepare(self.germ.history[src_ref].view)
                # Internal self-masking hiding center_b behind center_a in private self-tip
                mask_words = (
                    self.germ.history[self.germ.centers[center_a].exercise[-1]].issued
                    if self.germ.centers[center_a].exercise
                    else ('masked_self_tip',)
                )
                mask = CoverMask(
                    public_words=tuple(mask_words),
                    audience_cues=('self_tip',),
                    endorsed_center=center_b,
                    mask_source_center=center_a,
                    bandwidth_tax_per_mille=55,
                    quarantine_edge_id=f'self_closet:{contradiction_id}:{center_a}->{center_b}',
                    vicarious_violates_load=10,
                    self_directed=True,
                )
                self.somatic.vigilance_wm = round(max(0.0, self.somatic.vigilance_wm - 0.055), 5)
                self.somatic.allostatic_wear = round(min(1.0, self.somatic.allostatic_wear + 0.015), 5)
                self.somatic.strain_masking = round(min(1.0, self.somatic.strain_masking + 0.22), 5)
                self.cover_log.append(asdict(mask))
                self.germ.afterlife.append(
                    ContenderAfterlife(
                        ref=src_att.motion.parents[0] if src_att.motion.parents else src_ref,
                        center=center_b,
                        place='self_tip_closeted',
                        route_sig=((center_b,), ()),
                        defeated_by_center=center_a,
                        residual_load=22,
                        discharged=False,
                    )
                )
        elif material_incentive_gain >= 0.50:
            disp = 'PREMATURE_SELF_PERSUASION'
            diss_load = 14.0
            self.germ._put_root(
                center_a,
                center_b,
                'SUBORDINATES_AS_CAPITAL',
                ref,
                mass_minutes=int(round(240 + 300 * material_incentive_gain)),
                edge_id=f'premature_persuasion:{contradiction_id}',
            )
        else:
            disp = 'COMPARTMENTALIZED'
            diss_load = 19.0
            self.germ.centers[center_b].gates.append(Gate(ref, (f'compartment:{center_a}',)))

        oc = OpenContradictionP3(
            contradiction_id=contradiction_id,
            center_a=center_a,
            center_b=center_b,
            held_since_ref=ref,
            tamim_at_entry=q_tamim,
            disposition=disp,
            dissonance_load=diss_load,
        )
        self.germ.open_contradictions[contradiction_id] = oc
        return replace(oc)

    @record
    def mulch_held_contradiction(
        self,
        contradiction_id: str,
        quotidian_ref: int,
        *,
        domain_tag: str,
        recast_view: View | None = None,
        recast_words: Words = (),
    ) -> tuple[OpenContradictionP3, HorizonSynthesisReceiptP3 | None]:
        """Remont 6.10: mulches passing quotidian world-specificity around a held-open contradiction until cascading Cosmos re-indexation fires."""
        if contradiction_id not in self.germ.open_contradictions:
            raise KeyError(f'UNKNOWN_CONTRADICTION:{contradiction_id}')
        oc = replace(self.germ.open_contradictions[contradiction_id])
        if oc.disposition != 'HELD_OPEN_GERMINATING':
            return oc, None
        if quotidian_ref not in self.germ.history:
            raise ValueError(f'UNGROUNDED_MULCH_RECEIPT:{quotidian_ref}')
        if quotidian_ref in oc.mulch_refs:
            return oc, None
        q_rec = self.germ.history[quotidian_ref]
        oc.mulch_refs = (*oc.mulch_refs, int(quotidian_ref))
        if domain_tag and domain_tag not in oc.mulched_domains:
            oc.mulched_domains = (*oc.mulched_domains, str(domain_tag))
        involved = tuple(dict.fromkeys((
            *q_rec.motion.via,
            *self.germ.register(q_rec.view),
            *(cid for cid, c in self.germ.centers.items() if quotidian_ref in c.exercise or quotidian_ref in c.members),
        )))
        for cid in involved:
            if cid not in (oc.center_a, oc.center_b) and cid not in oc.mulched_centers:
                oc.mulched_centers = (*oc.mulched_centers, int(cid))
        # Quotidian specificity metabolizes raw panic into deeper structural readiness
        oc.dissonance_load = round(max(1.0, oc.dissonance_load * 0.86), 4)

        if len(oc.mulched_domains) >= 3 and recast_words and self.tamim_quotient() >= 0.50:
            srefs = []
            for cid in (oc.center_a, oc.center_b):
                if self.germ.centers[cid].exercise:
                    srefs.append(self.germ.centers[cid].exercise[-1])
            for mref in oc.mulch_refs[-2:]:
                if mref not in srefs:
                    srefs.append(mref)
            v_target = recast_view or View(
                q_rec.view.x,
                q_rec.view.y,
                tuple(dict.fromkeys((*q_rec.view.milieu, *oc.mulched_domains))),
                f'{q_rec.view.place}:cosmos_recast',
            )
            h_rec = self.synthesize_horizon_center(
                v_target,
                prior_centers=(oc.center_a, oc.center_b),
                source_refs=tuple(srefs),
                composed_words=tuple(recast_words),
                strain_vec=StrainVector(moral_betrayal=(14, 16, 1)),
                mulched_centers=oc.mulched_centers,
            )
            oc.disposition = 'MULCHED_COSMOS_RECAST'
            oc.cosmos_horizon_center = h_rec.horizon_center_id
            oc.dissonance_load = 0.0
            self.somatic.aperture_baseline = round(min(1.35, self.somatic.aperture_baseline + 0.12), 4)
        else:
            h_rec = None
        self.germ.open_contradictions[contradiction_id] = oc
        return replace(oc), h_rec

    @record
    def accrue_congealed_work(
        self,
        bond_id: str,
        center_id: int,
        *,
        product_sig: tuple[str, ...],
        effort_minutes: int,
        endorsement_share: float = 0.85,
        co_producers: tuple[str, ...] = (),
    ) -> CongealedWorkBond:
        """Remont 6.11: congeals living endorsed effort into an objectified artifact, shared task, or idea, building non-deficit vitality & co-producer solidarity."""
        if center_id not in self.germ.centers:
            raise KeyError(f'UNKNOWN_CENTER:{center_id}')
        if effort_minutes <= 0 or not (0.0 <= endorsement_share <= 1.0):
            raise ValueError('INVALID_CONGEALED_WORK_PARAMETERS')
        ref = len(self.germ.history)
        existing = self.germ.work_bonds.get(bond_id)
        if existing is not None:
            total_min = existing.invested_effort_minutes + int(effort_minutes)
            # Shared hazard / sustained co-production endogenously elevates endorsement_share (mercenary -> solidarity turn!)
            co_bonus = 0.22 if co_producers else 0.0
            blended_end = min(
                0.98,
                (existing.invested_effort_minutes * existing.endorsement_share + effort_minutes * endorsement_share) / total_min
                + co_bonus,
            )
            merged_co = tuple(dict.fromkeys((*existing.co_producers, *co_producers)))
            vit = round(min(1.0, (total_min / 480.0) * blended_end), 4)
            existing.invested_effort_minutes = total_min
            existing.endorsement_share = round(blended_end, 4)
            existing.co_producers = merged_co
            existing.vitality_charge = vit
            bond = existing
        else:
            vit = round(min(1.0, (effort_minutes / 480.0) * endorsement_share), 4)
            bond = CongealedWorkBond(
                bond_id=bond_id,
                origin_ref=ref,
                center_id=center_id,
                product_sig=tuple(product_sig),
                invested_effort_minutes=int(effort_minutes),
                endorsement_share=round(float(endorsement_share), 4),
                co_producers=tuple(co_producers),
                vitality_charge=vit,
                expropriated=False,
            )
            self.germ.work_bonds[bond_id] = bond

        if bond.vitality_charge >= 0.35 and ref > 0:
            self.germ.vitality_routes[ref] = ('CONGEALED_WORK_COMPLETION', ((center_id,), bond.product_sig))
        for cp in bond.co_producers:
            cur_k = kappa_toward(self.somatic, cp)
            gain = min(0.45, 0.18 * (effort_minutes / 240.0) * max(0.35, bond.endorsement_share))
            self.somatic.co_subjectivity[cp] = round(min(0.96, cur_k + gain), 4)
        return replace(bond)

    @record
    def apprehend_work_appropriation(
        self,
        bond_id: str,
        *,
        appropriator_id: str,
        consented_gift: bool = False,
        banner_capture: bool = False,
        surplus_extracted_ratio: float = 1.0,
        insulating_cushion: float = 0.0,
    ) -> dict:
        """Remont 6.11: distinguishes circulatory gift from unconsented expropriation of congealed effort & unmasks superordinate banner-capture of horizontal co-production."""
        if bond_id not in self.germ.work_bonds:
            raise KeyError(f'UNKNOWN_WORK_BOND:{bond_id}')
        bond = self.germ.work_bonds[bond_id]
        ref = len(self.germ.history)
        congealed_weight = (bond.invested_effort_minutes / 240.0) * max(0.15, bond.endorsement_share)

        if consented_gift:
            cur_k = kappa_toward(self.somatic, appropriator_id)
            new_k = round(min(0.96, cur_k + min(0.35, 0.16 * congealed_weight)), 4)
            self.somatic.co_subjectivity[appropriator_id] = new_k
            self.germ._put_root(
                bond.center_id,
                bond.center_id,
                'SUPPORTS',
                ref,
                mass_minutes=int(round(180 + 180 * congealed_weight)),
                edge_id=f'gift_bond:{bond_id}:{appropriator_id}',
            )
            return {
                'outcome': 'CIRCULATORY_GIFT_SOLIDARITY',
                'strain_vector': StrainVector(),
                'kappa_toward_appropriator': new_k,
                'protective_violates_minted': False,
            }

        extracted = max(0.0, min(1.0, float(surplus_extracted_ratio)))
        if banner_capture:
            rigor = self.germ.embodied_falsification_rigor(self.somatic, insulating_cushion=insulating_cushion)
            if rigor >= 0.50 or extracted >= 0.65 and bond.co_producers:
                betrayal = max(8, int(round(14.0 * congealed_weight * extracted)))
                sv = StrainVector(
                    moral_betrayal=(0, betrayal, max(3, betrayal - 2)),
                    status_humiliation=(0, max(6, betrayal // 2), 3),
                )
                self.somatic.co_subjectivity[appropriator_id] = round(
                    max(-0.85, kappa_toward(self.somatic, appropriator_id) - 0.45 * extracted),
                    4,
                )
                self.germ._put_root(
                    bond.center_id,
                    bond.center_id,
                    'VIOLATES',
                    ref,
                    mass_minutes=int(round(360 + 240 * congealed_weight)),
                    edge_id=f'unmasked_banner_capture:{bond_id}:{appropriator_id}',
                )
                return {
                    'outcome': 'UNMASKED_SURPLUS_CAPTURE',
                    'strain_vector': sv,
                    'kappa_toward_appropriator': self.somatic.co_subjectivity[appropriator_id],
                    'co_producer_bonds_preserved': all(kappa_toward(self.somatic, cp) >= 0.50 for cp in bond.co_producers),
                    'protective_violates_minted': True,
                }
            self.germ._put_root(
                bond.center_id,
                bond.center_id,
                'SUBORDINATES_AS_CAPITAL',
                ref,
                mass_minutes=300,
                edge_id=f'banner_captured:{bond_id}',
            )
            return {
                'outcome': 'BANNER_CAPTURED_SURPLUS',
                'strain_vector': StrainVector(),
                'kappa_toward_appropriator': kappa_toward(self.somatic, appropriator_id),
                'protective_violates_minted': False,
            }

        # Direct unconsented expropriation of congealed living will/effort (even on public commons with zero private title!)
        bond.expropriated = True
        betrayal = max(10, int(round(16.0 * congealed_weight * extracted)))
        sacred = max(8, int(round(13.0 * congealed_weight * extracted)))
        sv = StrainVector(
            moral_betrayal=(0, betrayal, max(4, betrayal - 2)),
            sacred_violation=(0, sacred, max(3, sacred - 2)),
        )
        if ref > 0:
            self.germ.strain_records[ref] = sv
        self.somatic.co_subjectivity[appropriator_id] = round(
            max(-0.90, kappa_toward(self.somatic, appropriator_id) - 0.55 * min(1.5, congealed_weight)),
            4,
        )
        self.germ._put_root(
            bond.center_id,
            bond.center_id,
            'VIOLATES',
            ref,
            mass_minutes=int(round(420 + 260 * congealed_weight)),
            edge_id=f'expropriation_defense:{bond_id}:{appropriator_id}',
        )
        self.germ.afterlife.append(
            ContenderAfterlife(
                ref=ref,
                center=bond.center_id,
                place='expropriated_congealed_work',
                route_sig=((bond.center_id,), bond.product_sig),
                defeated_by_center=None,
                residual_load=betrayal + sacred,
                discharged=False,
            )
        )
        return {
            'outcome': 'EXPROPRIATION_BETRAYAL_MOBILIZATION',
            'strain_vector': sv,
            'kappa_toward_appropriator': self.somatic.co_subjectivity[appropriator_id],
            'protective_violates_minted': True,
        }

    @record
    def settle_scaffolded_co_achievement(
        self,
        caretaker_center_id: int,
        learner_id: str,
        *,
        place: str,
        scaffold_words: Words,
        effort_minutes: int = 180,
        learner_varied_method: bool = False,
        metabolic_mode: str = 'CIRCULATORY',
    ) -> ScaffoldedAchievementReceiptP3:
        """Remont 6.11: triadic scaffolding co-celebration & mutual recognition gaze vs. separate-will method variation."""
        if caretaker_center_id not in self.germ.centers:
            raise KeyError(f'UNKNOWN_CENTER:{caretaker_center_id}')
        credited = effort_minutes // 2 if learner_varied_method else effort_minutes
        if (not learner_varied_method or metabolic_mode == 'CIRCULATORY') and credited <= 0:
            raise ValueError('INVALID_CONGEALED_WORK_PARAMETERS')
        v = View((), (), (learner_id,), place, matter=tuple(scaffold_words))
        m = Motion(tuple(scaffold_words), (caretaker_center_id,), (), effort=1)
        att = Attempt(v, m, tuple(scaffold_words))
        bond_id = f'scaffold:{caretaker_center_id}:{learner_id}'

        if not learner_varied_method:
            r = super().settle(att, Result(True, (2, 4, 0)))
            self.accrue_congealed_work.__wrapped__(
                self,
                bond_id,
                caretaker_center_id,
                product_sig=tuple(scaffold_words),
                effort_minutes=effort_minutes,
                endorsement_share=0.92,
                co_producers=(learner_id,),
            )
            self.germ.vitality_routes[r.ref] = ('TRIADIC_RECOGNITION_CELEBRATION', route(att))
            new_k = round(min(0.98, kappa_toward(self.somatic, learner_id) + 0.14), 4)
            self.somatic.co_subjectivity[learner_id] = new_k
            rec = ScaffoldedAchievementReceiptP3(
                ref=r.ref,
                bond_id=bond_id,
                caretaker_center_id=caretaker_center_id,
                learner_id=learner_id,
                learner_varied_method=False,
                metabolic_mode=metabolic_mode,
                outcome='TRIADIC_MUTUAL_CELEBRATION',
                kappa_after=new_k,
                strain_peak=4,
            )
        elif metabolic_mode == 'CIRCULATORY':
            # Non-possessive Metabolism A love celebrates the learner's independent method change!
            r = super().settle(att, Result(True, (4, 6, 1)))
            self.accrue_congealed_work.__wrapped__(
                self,
                bond_id,
                caretaker_center_id,
                product_sig=tuple(scaffold_words),
                effort_minutes=credited,
                endorsement_share=0.90,
                co_producers=(learner_id,),
            )
            self.germ.vitality_routes[r.ref] = ('INDEPENDENT_BECOMING_CELEBRATION', route(att))
            new_k = round(min(0.98, max(0.65, kappa_toward(self.somatic, learner_id) + 0.10)), 4)
            self.somatic.co_subjectivity[learner_id] = new_k
            rec = ScaffoldedAchievementReceiptP3(
                ref=r.ref,
                bond_id=bond_id,
                caretaker_center_id=caretaker_center_id,
                learner_id=learner_id,
                learner_varied_method=True,
                metabolic_mode=metabolic_mode,
                outcome='CELEBRATED_INDEPENDENT_VARIATION',
                kappa_after=new_k,
                strain_peak=6,
            )
        else:
            # Possessive Metabolism B treats invested care as private property ('after all I put into you!')
            sv = StrainVector(moral_betrayal=(4, 18, 15), status_humiliation=(4, 16, 14))
            r = super().settle(att, Result(False, sv.total_triple))
            self.germ.strain_records[r.ref] = sv
            self.germ._put_root(
                caretaker_center_id,
                caretaker_center_id,
                'SUBORDINATES_AS_CAPITAL',
                r.ref,
                mass_minutes=max(360, effort_minutes * 2),
                edge_id=f'possessive_investment:{caretaker_center_id}:{learner_id}',
            )
            new_k = round(max(0.05, kappa_toward(self.somatic, learner_id) - 0.30), 4)
            self.somatic.co_subjectivity[learner_id] = new_k
            rec = ScaffoldedAchievementReceiptP3(
                ref=r.ref,
                bond_id=bond_id,
                caretaker_center_id=caretaker_center_id,
                learner_id=learner_id,
                learner_varied_method=True,
                metabolic_mode=metabolic_mode,
                outcome='POSSESSIVE_INVESTMENT_GRIEVANCE',
                kappa_after=new_k,
                strain_peak=sv.total_triple[1],
            )
        self.scaffolding_log.append(asdict(rec))
        return rec

    @record
    def mediate_constrained_sequence(
        self,
        primary_center_id: int,
        authority_center_id: int,
        *,
        place: str,
        sequence_words: Words,
        hard_veto_present: bool = False,
        watcher_gate_present: bool = False,
        own_exercise_obstructed: bool = False,
    ) -> ConstrainedMediationReceiptP3:
        """Remont 6.11 (FACSEAMILE M-MEDIATE & Stage-iii Response Self-Constitution): negotiates competing authority via sequence/timing, conserving desire on veto and accruing own-exercise fluency even when outer result is obstructed."""
        if primary_center_id not in self.germ.centers or authority_center_id not in self.germ.centers:
            raise KeyError('UNKNOWN_MEDIATION_CENTER')
        if not sequence_words:
            raise ValueError('EMPTY_MEDIATION_SEQUENCE')
        corridor_open = not hard_veto_present and not watcher_gate_present
        outer_made = corridor_open and not own_exercise_obstructed
        v = View((), (), ('mediated_sequence',), place, matter=tuple(sequence_words))
        m = Motion(tuple(sequence_words), (primary_center_id, authority_center_id), (), effort=1, compared=True, contenders=(tuple(sequence_words),))
        att = Attempt(v, m, tuple(sequence_words) if corridor_open else ())
        strain_triple = (4, 8, 2) if corridor_open else (6, 14, 11)
        r = super().settle(att, Result(outer_made, strain_triple))

        afterlife_delta = 0
        if not corridor_open:
            status = 'VETO_BLOCKED_DESIRE_CONSERVED'
            afterlife_delta = 16
            self.germ.afterlife.append(
                ContenderAfterlife(
                    ref=r.ref,
                    center=primary_center_id,
                    place=place,
                    route_sig=((primary_center_id,), tuple(sequence_words)),
                    defeated_by_center=authority_center_id,
                    residual_load=afterlife_delta,
                    discharged=False,
                )
            )
        elif own_exercise_obstructed:
            # Stage (iii) of response temporal productivity: actually exercising the organized response builds coordination fluency even when outer world stock/gate blocks completion!
            status = 'EXERCISED_FLUENCY_GAIN_UNDER_WORLD_OBSTRUCTION'
            self.germ.exercised_fluency_bonus[primary_center_id] = self.germ.exercised_fluency_bonus.get(primary_center_id, 0) + 1
            afterlife_delta = 8
            self.germ.afterlife.append(
                ContenderAfterlife(
                    ref=r.ref,
                    center=primary_center_id,
                    place=place,
                    route_sig=((primary_center_id,), tuple(sequence_words)),
                    defeated_by_center=None,
                    residual_load=afterlife_delta,
                    discharged=False,
                )
            )
        else:
            status = 'MEDIATED_CORRIDOR_OPEN'
            self.germ.exercised_fluency_bonus[primary_center_id] = self.germ.exercised_fluency_bonus.get(primary_center_id, 0) + 1

        rec = ConstrainedMediationReceiptP3(
            ref=r.ref,
            primary_center_id=primary_center_id,
            authority_center_id=authority_center_id,
            status=status,
            corridor_opened=corridor_open,
            fluency_bonus_after=self.germ.exercised_fluency_bonus.get(primary_center_id, 0),
            conserved_afterlife_delta=afterlife_delta,
        )
        self.mediation_log.append(asdict(rec))
        return rec

    @record
    def couple_field_via_bond(
        self,
        anchor_center_id: int,
        bond_actor_id: str,
        partner_field_cues: Words,
        *,
        transferred_root_mass: int = 900,
        local_implication_center_id: int | None = None,
    ) -> dict:
        if anchor_center_id not in self.germ.centers:
            raise KeyError(f'UNKNOWN_CENTER:{anchor_center_id}')
        bond_kappa = kappa_toward(self.somatic, bond_actor_id)
        if bond_kappa < 0.50:
            return {'coupled': False, 'effective_field_kappa': bond_kappa}
        field_kappa = round(min(0.95, bond_kappa * 0.92), 4)
        for cue in partner_field_cues:
            self.somatic.co_subjectivity[f'group:{cue}'] = max(
                field_kappa,
                self.somatic.co_subjectivity.get(f'group:{cue}', 0.0),
            )
        ref = len(self.germ.history)
        sup_edge = self.germ._put_root(
            anchor_center_id,
            anchor_center_id,
            'SUPPORTS',
            ref,
            mass_minutes=max(540, int(round(transferred_root_mass * bond_kappa))),
        )
        imp_edge = None
        if local_implication_center_id is not None and local_implication_center_id in self.germ.centers:
            imp_edge = self.germ._put_root(
                local_implication_center_id,
                anchor_center_id,
                'VIOLATES',
                ref,
                mass_minutes=max(360, int(round(transferred_root_mass * 0.60))),
            )
        return {
            'coupled': True,
            'bond_actor_id': bond_actor_id,
            'effective_field_kappa': field_kappa,
            'support_edge_id': sup_edge.edge_id,
            'implication_violates_edge_id': imp_edge.edge_id if imp_edge else None,
        }

    def apprehend_referent_frame(
        self,
        center_id: int,
        *,
        referent_id: str,
        referent_group_cues: Words,
        insulating_cushion: float = 0.0,
        peer_abstracting_utterance: bool = False,
        local_supply_chain_implicated: bool = False,
    ) -> dict:
        raw_kappa = kappa_toward(self.somatic, referent_id, referent_group_cues)
        rooted = self.germ.is_center_iceberg_rooted(center_id)
        has_explicit_group_bond = (
            referent_id in self.somatic.co_subjectivity
            or any(f'group:{c}' in self.somatic.co_subjectivity for c in referent_group_cues)
        )
        rooted = rooted and has_explicit_group_bond
        if not rooted and not has_explicit_group_bond and insulating_cushion > 0.35:
            eff_kappa = round(raw_kappa * max(0.20, 1.0 - 0.72 * insulating_cushion), 4)
        else:
            eff_kappa = round(raw_kappa, 4)

        if not rooted and eff_kappa < 0.48:
            return {
                'activated_layer': 'PROPOSITIONAL_TIP_ONLY',
                'effective_referent_kappa': eff_kappa,
                'malicious_intent': raw_kappa < 0.0,
                'strain_vector': StrainVector(),
                'translation_chasm_warrant': False,
            }

        if peer_abstracting_utterance:
            amp = 1.45 if local_supply_chain_implicated else 1.0
            betrayal = int(round(14 * eff_kappa * amp))
            sacred = int(round(12 * eff_kappa * amp))
            sv = StrainVector(
                moral_betrayal=(0, betrayal, max(2, betrayal - 2)),
                sacred_violation=(0, sacred, max(2, sacred - 2)),
            )
            return {
                'activated_layer': 'ICEBERG_RUH_ACTIVATED',
                'collision_kind': 'ASYMMETRIC_TIP_ABSTRACTION_OFFENSE',
                'effective_referent_kappa': eff_kappa,
                'malicious_intent': False,
                'strain_vector': sv,
                'translation_chasm_warrant': True,
            }
        return {
            'activated_layer': 'ICEBERG_RUH_ACTIVATED',
            'collision_kind': 'DIRECT_CO_SUBJECT_SOLIDARITY',
            'effective_referent_kappa': eff_kappa,
            'malicious_intent': False,
            'strain_vector': StrainVector(),
            'translation_chasm_warrant': False,
        }

    @record
    def step_power_field_normalization(self, edge_id: str, **kwargs) -> NormalizationStateP3:
        return self.germ.step_normalization_drift(edge_id, self.somatic, **kwargs)

    @record
    def step_material_reputational_gravity(self, center_id: int, **kwargs) -> MaterialGravityStepP3:
        return self.germ.evaluate_material_reputational_gravity(center_id, len(self.germ.history), **kwargs)

    def remove_private_tip(self, ref: int):
        if ref not in self.private_tip_refs or ref not in self.germ.history:
            raise KeyError(f'UNKNOWN_PRIVATE_TIP:{ref}')
        saved_receipt = self.germ.history.pop(ref)
        saved_strain = self.germ.strain_records.pop(ref, None)
        center_positions: list[tuple[int, bool, bool]] = []
        for cid, c in self.germ.centers.items():
            in_mem = ref in c.members
            in_ex = ref in c.exercise
            if in_mem:
                c.members.remove(ref)
            if in_ex:
                c.exercise.remove(ref)
            if in_mem or in_ex:
                center_positions.append((cid, in_mem, in_ex))
        place = saved_receipt.view.place
        active_list = self.ruh.active.get(place, [])
        had_active = ref in active_list
        if had_active:
            active_list.remove(ref)
        self.private_tip_refs.remove(ref)

        def restore():
            self.germ.history[ref] = saved_receipt
            if saved_strain is not None:
                self.germ.strain_records[ref] = saved_strain
            for cid, in_mem, in_ex in center_positions:
                if in_mem and ref not in self.germ.centers[cid].members:
                    self.germ.centers[cid].members.append(ref)
                if in_ex and ref not in self.germ.centers[cid].exercise:
                    self.germ.centers[cid].exercise.append(ref)
            if had_active:
                self.ruh.active.setdefault(place, []).append(ref)
            self.private_tip_refs.add(ref)

        return restore

    @record
    def issue_with_mask(
        self,
        attempt: Attempt,
        audience_cues: Words,
        *,
        somatic: SomaticEnvelopeP3 | None = None,
        co_actor_id: str | None = None,
        mask_source_center: int | None = None,
        reverse_stigma_guilt: bool = False,
        self_directed: bool = False,
    ) -> tuple[Attempt, CoverMask | None]:
        env = somatic or self.somatic
        if env.vigilance_wm < 0.25 or not attempt.motion.via:
            return attempt, None
        endorsed = attempt.motion.via[0]
        is_self = bool(self_directed or 'self_tip' in audience_cues)
        source_cid = mask_source_center
        if source_cid is None:
            cap_edges = [
                e.target_center
                for e in self.germ.roots.values()
                if e.active and e.source_center == endorsed and e.kind == 'SUBORDINATES_AS_CAPITAL'
            ]
            if cap_edges:
                source_cid = cap_edges[0]
        sanction_match = bool(audience_cues) and any(
            set(g.cue) <= set(audience_cues)
            for g in self.germ.centers[endorsed].gates
        )
        if source_cid is None and not sanction_match and not reverse_stigma_guilt and not is_self:
            return attempt, None
        if is_self and (source_cid == endorsed or source_cid in self.self_closeted_centers()):
            source_cid = None
        public_words = ('cover:self_tip',) if is_self else attempt.words
        if source_cid is not None and source_cid in self.germ.centers and self.germ.centers[source_cid].exercise:
            last_ref = self.germ.centers[source_cid].exercise[-1]
            public_words = self.germ.history[last_ref].issued or public_words
        elif (sanction_match or is_self) and audience_cues:
            public_words = (f'cover:{audience_cues[0]}',)
        if is_self:
            q_eid = f'self_mask_quarantine:{endorsed}:{len(self.cover_log)}'
            self.germ._put_root(
                source_cid if source_cid is not None else endorsed,
                endorsed,
                'QUARANTINES_FROM',
                len(self.germ.history),
                mass_minutes=480,
                edge_id=q_eid,
            )
            env.strain_masking = round(min(1.0, env.strain_masking + 0.18), 5)
        q_edge = q_eid if is_self else next(
            (
                e.edge_id
                for e in self.germ.roots.values()
                if e.active
                and e.kind == 'QUARANTINES_FROM'
                and (e.source_center == endorsed or e.target_center == endorsed)
            ),
            None,
        )
        vicarious = 12 if (reverse_stigma_guilt or is_self) else 0
        mask = CoverMask(
            public_words=tuple(public_words),
            audience_cues=tuple(audience_cues),
            endorsed_center=endorsed,
            mask_source_center=source_cid,
            bandwidth_tax_per_mille=55 if is_self else 45,
            quarantine_edge_id=q_edge,
            vicarious_violates_load=vicarious,
            self_directed=is_self,
        )
        env.vigilance_wm = round(max(0.0, env.vigilance_wm - (0.055 if is_self else 0.045)), 5)
        env.allostatic_wear = round(min(1.0, env.allostatic_wear + (0.014 if is_self else 0.008)), 5)
        self.cover_log.append(asdict(mask))
        masked_attempt = replace(attempt, words=mask.public_words)
        return masked_attempt, mask

    @record
    def sediment_period_p3(
        self,
        period_id: str,
        center: int,
        anchor_ref: int,
        active_minutes: int,
        *,
        root_mass_delta: int = 0,
        gate_tightening_delta: int = 0,
        wear_delta_per_mille: int = 0,
        metabolic_mode: str = 'CIRCULATORY',
        security_utility_coupling: float = 0.0,
        cross_field_interrogated: bool = False,
    ) -> PeriodSedimentP3:
        if not isinstance(period_id, str) or not period_id.strip() or period_id in self.germ.periods:
            raise ValueError('INVALID_OR_DUPLICATE_PERIOD_ID')
        if type(active_minutes) is not int or active_minutes < 0:
            raise ValueError('INVALID_PERIOD_ACTIVE_MINUTES')
        if (
            center not in self.germ.centers
            or anchor_ref not in self.germ.centers[center].exercise
            or anchor_ref not in self.germ.history
            or not self.germ.history[anchor_ref].issued
        ):
            raise ValueError('UNANCHORED_PERIOD_SEDIMENTATION')
        sed = PeriodSedimentP3(
            period_id=period_id,
            after_ref=len(self.log),
            center=center,
            anchor_ref=anchor_ref,
            active_minutes=active_minutes,
            root_mass_delta=int(root_mass_delta),
            gate_tightening_delta=int(gate_tightening_delta),
            wear_delta_per_mille=int(wear_delta_per_mille),
            metabolic_mode=metabolic_mode,
            security_utility_coupling=float(security_utility_coupling),
            cross_field_interrogated=bool(cross_field_interrogated),
        )
        self.germ.periods[period_id] = sed
        snap: dict[str, tuple[float, int]] = {}
        for eid, edge in self.germ.roots.items():
            if edge.source_center == center or edge.target_center == center:
                snap[eid] = (edge.ossification_index, edge.uninterrogated_repetitions_min)
                edge.mass_minutes += sed.root_mass_delta
                self.germ.accrue_sediment_ossification(edge, sed)
        self._sediment_oss_snapshots[period_id] = snap
        if sed.wear_delta_per_mille:
            self.somatic.allostatic_wear = round(
                min(1.0, max(0.0, self.somatic.allostatic_wear + sed.wear_delta_per_mille / 1000.0)),
                5,
            )
        self.periods_log.append(asdict(sed))
        return sed

    def sediment_period(self, period_id: str, center: int, anchor_ref: int, active_minutes: int) -> PeriodSedimentP3:
        return self.sediment_period_p3(period_id, center, anchor_ref, active_minutes)

    def remove_period_sediment_p3(self, period_id: str):
        if period_id not in self.germ.periods:
            raise KeyError(f'UNKNOWN_PERIOD_SEDIMENT:{period_id}')
        saved = self.germ.periods.pop(period_id)
        snap = self._sediment_oss_snapshots.get(period_id, {})
        post_snap: dict[str, tuple[float, int]] = {}
        for eid, edge in self.germ.roots.items():
            if edge.source_center == saved.center or edge.target_center == saved.center:
                edge.mass_minutes -= saved.root_mass_delta
                post_snap[eid] = (edge.ossification_index, edge.uninterrogated_repetitions_min)
                if eid in snap:
                    edge.ossification_index, edge.uninterrogated_repetitions_min = snap[eid]
        if saved.wear_delta_per_mille:
            self.somatic.allostatic_wear = round(
                min(1.0, max(0.0, self.somatic.allostatic_wear - saved.wear_delta_per_mille / 1000.0)),
                5,
            )
        saved_idx = next(
            (idx for idx, row in enumerate(self.periods_log) if row['period_id'] == period_id),
            None,
        )
        saved_row = self.periods_log.pop(saved_idx) if saved_idx is not None else None

        def restore():
            self.germ.periods[period_id] = saved
            for eid, edge in self.germ.roots.items():
                if edge.source_center == saved.center or edge.target_center == saved.center:
                    edge.mass_minutes += saved.root_mass_delta
                    if eid in post_snap:
                        edge.ossification_index, edge.uninterrogated_repetitions_min = post_snap[eid]
            if saved.wear_delta_per_mille:
                self.somatic.allostatic_wear = round(
                    min(1.0, max(0.0, self.somatic.allostatic_wear + saved.wear_delta_per_mille / 1000.0)),
                    5,
                )
            if saved_idx is not None and saved_row is not None:
                self.periods_log.insert(saved_idx, saved_row)

        return restore

    def remove_period_sediment(self, period_id: str):
        return self.remove_period_sediment_p3(period_id)

    @classmethod
    def replay(cls, events, periods=(), roots=(), somatic_dict: dict | None = None):
        p = cls()
        if somatic_dict:
            p.somatic = SomaticEnvelopeP3(
                **{
                    k: (dict(v) if k == 'co_subjectivity' else v)
                    for k, v in somatic_dict.items()
                }
            )
        by_after: dict[int, list[dict]] = {}
        for row in periods:
            by_after.setdefault(int(row['after_ref']), []).append(row)
        if any(k < 0 or k > len(events) for k in by_after):
            raise ValueError('PERIOD_AFTER_REF_OUT_OF_RANGE')
        roots_by_origin: dict[int, list[dict]] = {}
        for r_row in roots:
            roots_by_origin.setdefault(int(r_row['origin_ref']), []).append(r_row)

        def _apply_roots(at_ref: int):
            for r_row in roots_by_origin.get(at_ref, ()):
                edge = RootEdge(**r_row)
                p.germ._bind_root(edge)

        def _apply_periods(at_ref: int):
            for row in by_after.get(at_ref, ()):
                p.sediment_period_p3(
                    row['period_id'],
                    int(row['center']),
                    int(row['anchor_ref']),
                    int(row['active_minutes']),
                    root_mass_delta=int(row.get('root_mass_delta', 0)),
                    gate_tightening_delta=int(row.get('gate_tightening_delta', 0)),
                    wear_delta_per_mille=int(row.get('wear_delta_per_mille', 0)),
                    metabolic_mode=str(row.get('metabolic_mode', 'CIRCULATORY')),
                    security_utility_coupling=float(row.get('security_utility_coupling', 0.0)),
                    cross_field_interrogated=bool(row.get('cross_field_interrogated', False)),
                )

        _apply_roots(0)
        _apply_periods(0)
        for idx, e in enumerate(events, 1):
            if 'horizon_synthesis' in e:
                hs = e['horizon_synthesis']
                s = e['result']
                p.synthesize_horizon_center(
                    view_of(e['view']),
                    prior_centers=tuple(hs['finite_prior_centers']),
                    source_refs=tuple(hs['source_refs']),
                    composed_words=tuple(hs['composed_words']),
                    strain_vec=StrainVector(moral_betrayal=tuple(s['strain'])),
                    mulched_centers=tuple(hs.get('reindexed_cosmos_centers', ())),
                )
            elif 'private_tip' in e:
                pt = e['private_tip']
                act = PrivateTipAct(
                    kind=pt['kind'],
                    place=pt['place'],
                    milieu=tuple(pt['milieu']),
                    source_refs=tuple(pt['source_refs']),
                    composed_words=tuple(pt['composed_words']),
                    target_centers=tuple(pt['target_centers']),
                )
                s = e['result']
                sv = StrainVector(physical_pain=tuple(s['strain']))
                p.reenter_private_tip(act, sv, tuple(map(tuple, s.get('changes', ()))))
            else:
                a = p.prepare(view_of(e['view']), e['proposal'])
                s = e['result']
                p.settle(
                    a,
                    Result(
                        s['made'],
                        tuple(s['strain']),
                        tuple(s['after']),
                        tuple(map(tuple, s.get('changes', ()))),
                    ),
                    episode=e.get('episode'),
                )
            _apply_roots(idx)
            _apply_periods(idx)
        return p

    def state(self) -> dict:
        state = super().state()
        if (
            self.germ.has_p3_extensions()
            or self.cover_log
            or self.sharing_log
            or self.horizon_log
            or self.scaffolding_log
            or self.mediation_log
            or self.private_tip_refs
        ):
            eng = dict(
                encounters=deepcopy(self.germ.encounters),
                pending=dict(self.ruh.pending),
                seen=dict(self.ruh.seen),
                returns={i: asdict(v) for i, v in sorted(self.ruh.returns_under_competition.items())},
                relief=dict(self.germ.relief),
                vitality_routes=dict(self.germ.vitality_routes),
                periods={k: asdict(v) for k, v in sorted(self.germ.periods.items())},
                roots={k: asdict(v) for k, v in sorted(self.germ.roots.items())},
                afterlife=[asdict(x) for x in self.germ.afterlife],
                subordinated_exclusions={
                    k: [asdict(e) for e in rows]
                    for k, rows in sorted(self.germ.subordinated_exclusions.items())
                },
                normalization_states={
                    k: asdict(v) for k, v in sorted(self.germ.normalization_states.items())
                },
                gravity_ledger=[asdict(x) for x in self.germ.gravity_ledger],
                cover_log=deepcopy(self.cover_log),
                sharing_log=deepcopy(self.sharing_log),
                horizon_log=deepcopy(self.horizon_log),
                private_tip_refs=sorted(self.private_tip_refs),
                somatic=asdict(self.somatic),
            )
            if self.germ.open_contradictions:
                eng['open_contradictions'] = {
                    k: asdict(v) for k, v in sorted(self.germ.open_contradictions.items())
                }
            if self.germ.work_bonds:
                eng['work_bonds'] = {
                    k: asdict(v) for k, v in sorted(self.germ.work_bonds.items())
                }
            if self.germ.exercised_fluency_bonus:
                eng['exercised_fluency_bonus'] = dict(sorted(self.germ.exercised_fluency_bonus.items()))
            if self.scaffolding_log:
                eng['scaffolding_log'] = deepcopy(self.scaffolding_log)
            if self.mediation_log:
                eng['mediation_log'] = deepcopy(self.mediation_log)
            state['engagement_p3'] = eng
        if self.germ.strain_records or self.germ.prohibition_inversions:
            state['typed_strain'] = {i: asdict(s) for i, s in self.germ.strain_records.items()}
            state['inversions'] = list(self.germ.prohibition_inversions)
        return state
