"""RuhP3: Solicited-only reciprocal co-action composition, open near-tie preservation & 3-regime bifurcation,
cross-place Root fusion & weaponization inversion, ProductSurface uptake, and existential boundary arbitration (Pass 3.3 Unified).

Zero world, household, survey, scheduler, biological/medical, ideological, or LLM imports.
"""
from dataclasses import replace
import math

from germ import Motion, View, Words, compose, fixed, recover, shared_start, signature
from material import field
from nucleus import Participation
from person import Attempt

from .germ_p3 import (
    GermP3,
    apprehend_features,
    exercised,
    route,
    route_from_receipt,
)
from .types_p3 import (
    BifurcationResolutionP3,
    DecisionP3,
    ProductSurface,
    ReturnP3,
    SituationP3,
    SomaticEnvelopeP3,
)


def is_live_attempt(a: Attempt) -> bool:
    """Fix B2-a: preserves multi-contender rivalry when shared_start yields a.words == ()."""
    return bool(a.motion.via) and (bool(a.words) or len(a.motion.contenders) > 1)


def _coerce_product_surface(item) -> ProductSurface | None:
    if isinstance(item, ProductSurface):
        return item
    if isinstance(item, dict) and 'marks' in item and 'place' in item:
        return ProductSurface(
            place=str(item['place']),
            feature_sig=tuple(item.get('feature_sig', ())),
            marks=tuple(item['marks']),
            shape=tuple(item.get('shape', ())),
            origin_cues=tuple(item.get('origin_cues', ())),
            portable=bool(item.get('portable', False)),
        )
    if isinstance(item, (tuple, list)) and len(item) == 3:
        place, _legacy_sheet, marks = item
        return ProductSurface(
            place=str(place),
            feature_sig=(f'arity:{len(marks)}',),
            marks=tuple(marks),
        )
    return None


class RuhP3(Participation):
    def __init__(self):
        super().__init__()
        self.pending: dict[str, tuple[int, int | None]] = {}
        self.seen: dict[str, int] = {}
        self.returns_under_competition: dict[int, ReturnP3] = {}

    def exposed(self, g: GermP3, products, *, aperture: float = 1.0) -> set[int]:
        """Fix B2-c & Seam 2: matches ProductSurface marks/signatures with zero raw container inspection."""
        matched: set[int] = set()
        for raw in products:
            ps = _coerce_product_surface(raw)
            if ps is None or not ps.marks:
                continue
            i = self.seen.get(ps.place)
            if i and i in g.history and g.perception(i):
                seen_marks = g.history[i].view.beside
                if seen_marks == ps.marks or (
                    aperture != 1.0 and bool(apprehend_features(seen_marks[:1], ps.marks, aperture=aperture))
                ):
                    matched.add(i)
            elif ps.portable:
                for ref, row in g.encounters.items():
                    if row.get('observed') and ref in g.history:
                        seen_marks = g.history[ref].view.beside
                        if seen_marks == ps.marks or bool(
                            apprehend_features(seen_marks, ps.marks, aperture=aperture)
                        ):
                            matched.add(ref)
        return matched

    def solicit_with_aperture(
        self,
        g: GermP3,
        v: View,
        *,
        aperture: float = 1.0,
        hostile_cues: Words = (),
        threat_salience: float = 0.0,
        sustained_load_ticks: int = 0,
        crisis_override: bool = False,
    ) -> Motion:
        """U1 + U3 solicitation supporting weaponization inversion, crisis home-fusion, and widened aperture."""
        routes = g.routes(v)
        via = tuple(k for k in routes if not g.centers[k].closed(v))
        inverted_anchors = g.detect_predatory_appropriation(v, via, hostile_cues)
        if inverted_anchors:
            for cid in inverted_anchors:
                c = g.centers[cid]
                for ref in reversed(c.exercise):
                    act = g.history[ref].issued
                    if act and not g.is_excluded_p3(c, v, act, crisis_override=True):
                        return Motion(act, (cid,), (ref,), effort=max(1, v.unit or 1), contenders=(act,))
        if aperture == 1.0 and not crisis_override:
            return self.solicit(g, v)
        space = field(v)
        if space is not None:
            return self.solicit(g, v)
        blocked = tuple(k for k in routes if k not in via)
        if v.matter and via:
            for k in via:
                c = g.centers[k]
                for path, refs in g.openings(c):
                    sig = signature(path)
                    known = {g.history[i].motion.part: refs for i in refs}
                    for part, parents in known.items():
                        fits = [
                            f
                            for f in apprehend_features(part, v.matter, aperture=aperture)
                            if signature(f) == sig and fixed(f) and fixed(f) != fixed(path)
                        ]
                        if fits:
                            targets = tuple(dict.fromkeys(fixed(f) for f in fits))
                            return Motion(
                                shared_start(targets),
                                via,
                                parents,
                                tuple(fits),
                                part,
                                targets,
                                effort=v.unit or 1,
                                compared=True,
                                contenders=targets,
                            )
        if crisis_override and via and v.pulse:
            return Motion(v.pulse, via, effort=v.unit or 1)
        m = self.solicit(g, v)
        if blocked and not m.blocked:
            m = replace(m, blocked=blocked)
        return m

    def compose_competing(self, g, a, competing):
        m, v, via = a.motion, a.view, a.motion.via
        if not m or not m.compared or not m.target or not m.part or len(m.contenders) != 1:
            return m
        if g.power(via, m.target) < len(m.target):
            return m
        next_act = self._offer(g, v, via)
        if not next_act or not next_act.effort or len(next_act.contenders) != 1:
            return m
        if not set(next_act.parents).isdisjoint(m.parents):
            return m
        if not all(set(g.history[i].view.milieu) <= set(v.milieu) for i in next_act.parents):
            return m
        if not any(
            other.words and not other.motion.readings and set(next_act.parents) <= set(other.motion.parents)
            for other in competing
        ):
            return m
        return replace(next_act, parents=(*m.parents, *next_act.parents))

    @staticmethod
    def inclusive_course(g, live):
        """Prefer a realized composition only when it can carry every rival's work."""
        grounds = {}
        for place, a in live.items():
            if not a.words or not a.view.matter or a.motion.readings:
                return None
            grounds[place] = {
                (k, path)
                for k in a.motion.via
                for path, refs in g.openings(g.centers[k])
                if set(refs) <= set(a.motion.parents)
                and g.power((k,), fixed(path)) == len(fixed(path))
                and (compose(path, a.view.matter) == a.words or recover(path, a.view.matter))
            }
        if not all(grounds.values()):
            return None
        return next(
            (
                place
                for place, paths in grounds.items()
                if all(paths > rival for key, rival in grounds.items() if key != place)
            ),
            None,
        )

    def classify_bifurcation_regime(
        self,
        g: GermP3,
        candidate_attempts: dict[str, Attempt],
        situation: SituationP3,
        somatic: SomaticEnvelopeP3 | None = None,
        *,
        clinamen_u: float | None = None,
    ) -> BifurcationResolutionP3:
        """Remont 6.7 + Anti-Closure Open-Tie Law: zero alphabetical tie-breaks; preserves open rivalry when un-disambiguated."""
        live_cands = {k: a for k, a in candidate_attempts.items() if is_live_attempt(a)}
        if not live_cands:
            return BifurcationResolutionP3('DETERMINED_SINGLE', None, False, None, False, False)
        if len(live_cands) == 1:
            (only_place,) = live_cands
            return BifurcationResolutionP3('DETERMINED_SINGLE', only_place, False, None, False, False)

        place_centers: dict[str, tuple[int, ...]] = {}
        place_masses: dict[str, int] = {}
        for pl, att in sorted(live_cands.items()):
            cids = tuple(att.motion.via) or g.register(att.view)
            place_centers[pl] = cids
            max_m = max(
                (e.mass_minutes for cid in cids for e in g.active_roots_for((cid,))),
                default=0,
            )
            place_masses[pl] = max_m

        sorted_by_mass = sorted(place_masses.items(), key=lambda kv: (-kv[1], kv[0]))
        top_m1 = sorted_by_mass[0][1]
        top_m2 = sorted_by_mass[1][1]
        all_cids = tuple(dict.fromkeys(cid for cids in place_centers.values() for cid in cids))
        cset = set(all_cids)
        mutual_violates = any(
            e.active and e.kind == 'VIOLATES' and e.source_center in cset and e.target_center in cset
            for e in g.roots.values()
        )
        afterlife_shi = g.undiscounted_afterlife_load(all_cids)

        if top_m1 >= 540 and top_m2 >= 540 and len(all_cids) >= 2 and (
            mutual_violates
            or afterlife_shi >= 16
            or (somatic is not None and somatic.allostatic_wear >= 0.35)
        ):
            return BifurcationResolutionP3(
                regime='ABSOLUTE_HORIZON_SYNTHESIS_WARRANT',
                selected_place=None,
                auxiliary_sign_used=False,
                clinamen_stamped=None,
                shi_critical_tipped=False,
                warrant_horizon_synthesis=True,
                colliding_centers=all_cids[:2],
            )

        somatic_temp = (
            0.08
            + 0.22 * somatic.drive_attenuation
            + 0.15 * max(0.0, 0.50 - somatic.vigilance_wm)
            if somatic is not None
            else 0.10
        )
        if top_m1 >= 360:
            for pl, cids in sorted(place_centers.items()):
                for cid in cids:
                    for edge in g.active_roots_for((cid,)):
                        thresh = int(round(max(edge.mass_minutes, edge.hysteretic_threshold) * (1.0 + 0.60 * edge.ossification_index)))
                        eff_shi = edge.accumulated_counter_load + int(round(0.50 * afterlife_shi))
                        if 0.90 <= (eff_shi / max(1, thresh)) < 1.05:
                            tipped = g.apply_hysteresis(
                                edge.edge_id, 0, targets=all_cids,
                                clinamen_u=clinamen_u if clinamen_u is not None else 0.25,
                                somatic_temp=somatic_temp,
                            )
                            alt_places = [k for k in sorted(live_cands) if k != pl]
                            chosen = alt_places[0] if (tipped and alt_places) else pl
                            return BifurcationResolutionP3(
                                regime='SHI_CRITICAL_BAND_TIPPING',
                                selected_place=chosen,
                                auxiliary_sign_used=False,
                                clinamen_stamped=round(float(clinamen_u), 6) if clinamen_u is not None else None,
                                shi_critical_tipped=tipped,
                                warrant_horizon_synthesis=False,
                                colliding_centers=all_cids[:2],
                            )

        aux_tokens = {
            tok
            for ps in situation.products
            for tok in (*ps.marks, *ps.origin_cues)
        } | {
            tok
            for att in live_cands.values()
            for tok in att.view.beside
        }
        if aux_tokens:
            aux_hits = [
                pl
                for pl, att in sorted(live_cands.items())
                if aux_tokens.intersection((*att.words, *att.view.milieu, *att.view.matter))
            ]
            if len(aux_hits) == 1:
                return BifurcationResolutionP3(
                    regime='VYGOTSKY_AUXILIARY_OR_CLINAMEN',
                    selected_place=aux_hits[0],
                    auxiliary_sign_used=True,
                    clinamen_stamped=None,
                    shi_critical_tipped=False,
                    warrant_horizon_synthesis=False,
                    colliding_centers=all_cids[:2],
                )

        drives: dict[str, float] = {}
        for pl, att in sorted(live_cands.items()):
            drives[pl] = (
                float(len(att.words))
                + 0.50 * float(len(att.motion.contenders))
                + float(place_masses[pl]) / 360.0
            )
        ranked_drives = sorted(drives.items(), key=lambda kv: -kv[1])
        max_d = ranked_drives[0][1]
        second_d = ranked_drives[1][1]
        if clinamen_u is None:
            if max_d - second_d > 1e-9:
                return BifurcationResolutionP3(
                    regime='DETERMINED_SINGLE',
                    selected_place=ranked_drives[0][0],
                    auxiliary_sign_used=False,
                    clinamen_stamped=None,
                    shi_critical_tipped=False,
                    warrant_horizon_synthesis=False,
                    colliding_centers=all_cids[:2],
                )
            # Zero alphabetical fallback: genuine equal tie remains open!
            return BifurcationResolutionP3(
                regime='OPEN_UNRESOLVED_RIVALRY',
                selected_place=None,
                auxiliary_sign_used=False,
                clinamen_stamped=None,
                shi_critical_tipped=False,
                warrant_horizon_synthesis=False,
                colliding_centers=all_cids[:2],
            )
        weights = {pl: math.exp((d - max_d) / max(0.05, somatic_temp)) for pl, d in sorted(drives.items())}
        total_w = sum(weights.values())
        u_clamped = max(0.0, min(0.999999, float(clinamen_u)))
        acc = 0.0
        chosen_pl = sorted(drives)[-1]
        for pl, w_val in weights.items():
            acc += w_val / total_w
            if u_clamped <= acc:
                chosen_pl = pl
                break
        return BifurcationResolutionP3(
            regime='VYGOTSKY_AUXILIARY_OR_CLINAMEN',
            selected_place=chosen_pl,
            auxiliary_sign_used=False,
            clinamen_stamped=round(u_clamped, 6),
            shi_critical_tipped=False,
            warrant_horizon_synthesis=False,
            colliding_centers=all_cids[:2],
        )

    def arbitrate_pools(
        self,
        g: GermP3,
        attempts: dict[str, Attempt],
        live: dict[str, Attempt],
        bids: dict[str, set[tuple[int, int]]],
        underway: set[str],
        situation: SituationP3,
        somatic: SomaticEnvelopeP3 | None = None,
    ) -> DecisionP3:
        """Fix B2-b + Astra inclusive_course composition."""
        crisis_places: set[str] = set()
        if situation.threat_cues or situation.world_hazard >= 0.70:
            support_anchors = {
                e.source_center
                for e in g.roots.values()
                if e.active and e.kind == 'SUPPORTS' and e.mass_minutes >= e.hysteretic_threshold
            }
            violating_centers = {
                e.source_center
                for e in g.roots.values()
                if e.active and e.kind == 'VIOLATES' and e.target_center in support_anchors
            }
            for place, a in live.items():
                if set(a.motion.via).intersection(support_anchors) and not set(a.motion.via).intersection(violating_centers):
                    crisis_places.add(place)
        if len(crisis_places) == 1 and not (situation.world_hazard >= 0.75 and somatic is not None and len(g.vitality_routes) > 0):
            (place,) = crisis_places
            return DecisionP3(attempts, place, 'crisis_root_fusion', warrant_packet=False)
        if len(crisis_places) > 1:
            return DecisionP3(attempts, None, 'unresolved_rivalry', warrant_packet=True)

        decomp_places: set[str] = set()
        if somatic is None or somatic.drive_attenuation <= 0.60:
            for place, a in live.items():
                if place in underway:
                    continue
                formerly_gated = bool(a.motion.blocked) or any(
                    bool(g.centers[k].gates) for k in a.motion.via if k in g.centers
                )
                if formerly_gated and (bool(a.motion.readings) or a.motion.compared):
                    decomp_places.add(place)
        if decomp_places and underway:
            if situation.threat_cues or (somatic is not None and somatic.allostatic_wear >= 0.45):
                if len(decomp_places) == 1:
                    (place,) = decomp_places
                    return DecisionP3(attempts, place, 'generative_decompression')
            return DecisionP3(attempts, None, 'unresolved_rivalry', warrant_packet=True)
        if len(decomp_places) == 1 and not bids:
            (place,) = decomp_places
            return DecisionP3(attempts, place, 'generative_decompression')

        for kind, pool in (
            ('recruited_return', bids),
            ('unfinished', underway),
            ('sole_power', live),
        ):
            if len(pool) > 1:
                if kind == 'sole_power':
                    joint = self.inclusive_course(g, live)
                    if joint is not None:
                        return DecisionP3(attempts, joint, 'composed_activity')
                return DecisionP3(attempts, None, 'unresolved_rivalry', warrant_packet=True)
            if pool:
                (place,) = pool
                chosen = live[place]
                if not chosen.words and len(chosen.motion.contenders) > 1:
                    return DecisionP3(attempts, None, 'unresolved_rivalry', warrant_packet=True)
                refs = tuple(sorted(bids.get(place, ())))
                return DecisionP3(attempts, place, kind, refs)
        return DecisionP3(attempts, None, 'no_grounded_act')

    def evaluate_existential_boundary(
        self,
        g: GermP3,
        decision: DecisionP3,
        situation: SituationP3,
        somatic: SomaticEnvelopeP3 | None,
    ) -> DecisionP3:
        """U9 + Astra all-relevant-routes foreclosure check."""
        if somatic is None:
            return decision

        high_mass_centers = [
            cid
            for cid in g.centers
            if any(
                e.active and (e.source_center == cid or e.target_center == cid) and e.mass_minutes >= e.hysteretic_threshold
                for e in g.roots.values()
            )
        ]

        def foreclosed(cid):
            c = g.centers[cid]
            relevant = [v for v in situation.surfaces if cid in g.routes(v) or c.closed(v)]
            return bool(relevant) and all(c.closed(v) for v in relevant)

        all_foreclosed = bool(high_mass_centers) and all(map(foreclosed, high_mass_centers))
        no_vitality = len(g.vitality_routes) == 0
        latest_strain_end = 0
        if g.strain_records:
            latest_ref = max(g.strain_records)
            latest_strain_end = g.strain_records[latest_ref].total_triple[2]
        burdensome_violator = latest_strain_end >= 75 and any(
            e.active and e.kind == 'VIOLATES' for e in g.roots.values()
        )
        eroded_floor = somatic.lethal_harm_gate_floor < 0.30
        if all_foreclosed and no_vitality and burdensome_violator and eroded_floor:
            return DecisionP3(
                attempts=decision.attempts,
                selected=None,
                grounds='trapped_strain_self_termination',
                sources=decision.sources,
                defeated_contenders=decision.defeated_contenders,
                existential_mode='TRAPPED_STRAIN_TERMINATION',
                warrant_packet=False,
            )

        if (
            situation.world_hazard >= 0.75
            and len(g.vitality_routes) > 0
            and somatic.lethal_harm_gate_floor >= 0.70
        ):
            core_roots = {
                e.source_center
                for e in g.roots.values()
                if e.active and e.kind == 'SUPPORTS' and e.mass_minutes >= e.hysteretic_threshold
            }
            violating_centers = {
                e.source_center
                for e in g.roots.values()
                if e.active and e.kind == 'VIOLATES' and e.target_center in core_roots
            }
            faithful_places = [
                place
                for place, a in decision.attempts.items()
                if is_live_attempt(a)
                and set(a.motion.via).intersection(core_roots)
                and not set(a.motion.via).intersection(violating_centers)
            ]
            escape_places = [
                place
                for place, a in decision.attempts.items()
                if is_live_attempt(a) and set(a.motion.via).intersection(violating_centers)
            ]
            if len(faithful_places) == 1 and (escape_places or decision.selected == faithful_places[0]):
                return replace(
                    decision,
                    selected=faithful_places[0],
                    grounds='root_fidelity_under_hazard',
                    existential_mode='ROOT_FIDELITY_UNDER_HAZARD',
                )
        return decision

    def engage(
        self,
        g: GermP3,
        attempts: dict[str, Attempt],
        products,
        *,
        situation: SituationP3 | None = None,
        somatic: SomaticEnvelopeP3 | None = None,
        aperture: float = 1.0,
    ) -> DecisionP3:
        sit = situation or SituationP3(surfaces=tuple(a.view for a in attempts.values()), products=tuple(products))
        live = {k: a for k, a in attempts.items() if is_live_attempt(a)}
        if len(live) > 1:
            for place, a in tuple(live.items()):
                m = self.compose_competing(g, a, [b for k, b in live.items() if k != place])
                if m is not a.motion:
                    attempts[place] = replace(a, motion=m, words=g.perform(m, a.view))
            live = {k: a for k, a in attempts.items() if is_live_attempt(a)}
        seen = self.exposed(g, products, aperture=aperture)
        bids: dict[str, set[tuple[int, int]]] = {}
        for place, a in live.items():
            for ref, link in self.returns_under_competition.items():
                keys = link.power[0]
                if (
                    not exercised(g, ref, keys)
                    or not exercised(g, link.start, keys)
                    or link.interruption not in g.history
                    or g.history[link.interruption].result.made
                    or route(a) != link.power
                ):
                    continue
                rivals = {route(b) for k, b in live.items() if k != place and b.words}
                if not rivals.intersection(link.alternatives):
                    continue
                for i in seen:
                    p_seen = g.perception(i)
                    p_wit = g.perception(link.witnessed)
                    if p_seen == p_wit or (
                        link.transformed_product_sig
                        and p_seen is not None
                        and tuple(map(str, p_seen[1])) == link.transformed_product_sig
                    ):
                        bids.setdefault(place, set()).add((ref, i))
        underway = {
            k
            for k, (start, _) in self.pending.items()
            if k in live
            and live[k].words
            and exercised(g, start, live[k].motion.via)
            and route_from_receipt(g.history[start]) == route(live[k])
        }
        decision = self.arbitrate_pools(g, attempts, live, bids, underway, sit, somatic=somatic)
        return self.evaluate_existential_boundary(g, decision, sit, somatic)

    def receive_episode(self, g: GermP3, r, row: dict):
        place = r.view.place
        if row.get('observed'):
            self.seen[place] = r.ref
            return
        if 'available' not in row:
            return
        old = self.pending.get(place)
        if not r.issued:
            if old:
                self.pending[place] = (old[0], r.ref)
            return
        seen = self.exposed(g, row.get('products', ()))
        intervening = [i for i in seen if old and old[1] and old[1] < i < r.ref]
        if old and old[1] and len(intervening) == 1:
            (observed,) = intervening
            power = route_from_receipt(r)
            rivals = {
                route(self_attempt)
                for k, self_attempt in row['available'].items()
                if k != place and self_attempt.words and self_attempt.motion.via
            }
            if (
                rivals
                and exercised(g, old[0], power[0])
                and route_from_receipt(g.history[old[0]]) == power
                and exercised(g, r.ref, power[0])
            ):
                p_obs = g.perception(observed)
                trans_sig = tuple(map(str, p_obs[1])) if p_obs else ()
                self.returns_under_competition[r.ref] = ReturnP3(
                    *old,
                    observed,
                    r.ref,
                    power,
                    tuple(sorted(rivals, key=repr)),
                    transformed_product_sig=trans_sig,
                )
        self.pending.pop(place, None)
        if row.get('more'):
            self.pending[place] = (r.ref, None)
        for i in seen:
            self.seen.pop(g.history[i].view.place, None)
