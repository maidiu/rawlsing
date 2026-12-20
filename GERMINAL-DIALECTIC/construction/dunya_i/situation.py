"""Determinations 1–5 Situation Constitution and WP-1 / WP-2 / WP-3 Auditing."""
from __future__ import annotations

from dataclasses import asdict
from itertools import combinations
from typing import Any

from .manifest import canonical_links_sample, canonical_words, setup_paths

setup_paths()
from germ import View, separate  # type: ignore
from material import field, point, walk  # type: ignore
from um_sorok_organism.world import (  # type: ignore
    effective_site_sensory_conditions,
    participant_encounter_channels,
)

FORBIDDEN_PSYCHOLOGICAL_MILIEU_TOKENS = frozenset(
    {
        "mother_exhausted",
        "needs_help",
        "resentful",
        "generous",
        "guilty",
        "obligated",
        "unfair",
        "work_mode",
        "study_mode",
        "selected_target",
    }
)


def _validate_milieu_tokens(tokens: Any) -> tuple[str, ...]:
    ordered = canonical_words(tokens)
    for tok in ordered:
        low = tok.lower()
        if low in FORBIDDEN_PSYCHOLOGICAL_MILIEU_TOKENS:
            raise ValueError(f"PSYCHOLOGICAL_MILIEU_SMUGGLING_FORBIDDEN:{tok}")
        if "_plus_" in low or "&&" in low:
            raise ValueError(f"SYNTHETIC_CUE_CONCATENATION_FORBIDDEN:{tok}")
    return ordered


def surface_bounds(surface: dict[str, Any]) -> tuple[int, ...]:
    if surface["medium"] == "graphite":
        return (int(surface["origin"]), 99, int(surface["length"]), 0)
    return (int(surface["origin"]), int(surface["origin"]) + int(surface["length"]))


class SituationBuilder:
    """Constitutes actor-local View strictly from worldly/bodily determinations 1–5."""

    @staticmethod
    def sensory_open(world: dict[str, Any], actor: dict[str, Any]) -> dict[str, bool]:
        aid = actor["id"]
        loc = world["positions"][aid]
        body = actor["body"]
        if body.get("sensor", 0.0) < 0.05 or body.get("illness", 0.0) > 0.95:
            return {"visual": False, "auditory": False}
        site_row = dict(world["sites"].get(loc, {}))
        actor_cond = world.get("neighbor_sensory_source", {}).get("actor_conditions", {}).get(aid, {})
        base_row = {
            "light": actor_cond.get("light", site_row.get("light", "lit")),
            "sightline": actor_cond.get("sightline", site_row.get("sightline", "unobstructed")),
            "sound_path": actor_cond.get("sound_path", site_row.get("sound_path", "audible")),
            "visual": actor_cond.get("visual", True),
            "hearing": actor_cond.get("hearing", True),
        }
        cond = effective_site_sensory_conditions(world, loc, base_row)
        visual = (
            cond.get("visual", True) is not False
            and cond.get("light", "lit") != "dark"
            and cond.get("sightline", "unobstructed") != "blocked"
        )
        auditory = cond.get("hearing", True) is not False and cond.get("sound_path", "audible") != "blocked"
        return {"visual": bool(visual), "auditory": bool(auditory)}

    @classmethod
    def witness_channel_open(
        cls,
        world: dict[str, Any],
        observer: dict[str, Any],
        source_actor_id: str,
    ) -> dict[str, bool]:
        obs_id = observer["id"]
        loc = world["positions"][obs_id]
        if world["positions"].get(source_actor_id) != loc:
            return {"visual": False, "auditory": False}
        base = cls.sensory_open(world, observer)
        aud, vis = participant_encounter_channels(
            world,
            obs_id,
            source_actor_id,
            loc,
            audible=base["auditory"],
            visible=base["visual"],
        )
        return {"visual": bool(vis), "auditory": bool(aud)}

    @classmethod
    def accessible_public_cues(
        cls,
        world: dict[str, Any],
        actor: dict[str, Any],
        extra_physical_signs: tuple[str, ...] = (),
    ) -> tuple[str, ...]:
        aid = actor["id"]
        loc = world["positions"][aid]
        channels = cls.sensory_open(world, actor)
        signs = list(extra_physical_signs)
        clock = world["clock"]
        for cue in world.get("cues", ()):
            if cue.get("location") != loc:
                continue
            if cue.get("private_to") not in (None, aid):
                continue
            if cue.get("last_access_clock", clock) < clock:
                continue
            mod = cue.get("modality", "visual")
            if mod == "visual" and not channels["visual"]:
                continue
            if mod == "auditory" and not channels["auditory"]:
                continue
            kind = cue.get("kind")
            if type(kind) is str and kind:
                signs.append(kind)
        return _validate_milieu_tokens(signs)

    @classmethod
    def build_surface_view(
        cls,
        world: dict[str, Any],
        actor: dict[str, Any],
        surface_id: str,
        *,
        company_signs: tuple[str, ...] = (),
        private_initiation: bool = False,
        witness_moving: bool = False,
        calibration_begin: bool = False,
        pulse_override: tuple[str, ...] = (),
    ) -> View:
        """Build a single-surface View keeping room location separate from surface place."""
        if pulse_override:
            raise ValueError("PULSE_PSYCHOLOGICAL_SMUGGLING_FORBIDDEN")
        aid = actor["id"]
        loc = world["positions"][aid]
        surfaces = world.get("dunya_surfaces", {})
        if surface_id not in surfaces:
            raise KeyError(f"UNKNOWN_SURFACE:{surface_id}")
        surface = surfaces[surface_id]
        if surface.get("site", loc) != loc:
            raise ValueError("SURFACE_OUTSIDE_ACTOR_SITE")

        channels = cls.sensory_open(world, actor)
        if not (channels["visual"] or channels["auditory"]):
            raise ValueError("ACTOR_SENSORILY_CLOSED")

        bounds = surface_bounds(surface)
        initial = point(bounds[::2])
        marks = tuple(surface.get("marks", ()))
        moving_marks = tuple(surface.get("moving", ()))
        moving_by = surface.get("moving_actor")

        can_witness_movement = False
        if witness_moving and moving_marks:
            if moving_by is None or moving_by == aid:
                can_witness_movement = channels["visual"]
            else:
                ch = cls.witness_channel_open(world, actor, moving_by)
                can_witness_movement = ch["visual"] or ch["auditory"]

        milieu = cls.accessible_public_cues(
            world,
            actor,
            extra_physical_signs=(surface["medium"], *company_signs),
        )
        pulse = (initial,) if (calibration_begin and not marks) else ()
        handles = (initial,) if private_initiation else None
        return View(
            x=bounds[0:2],
            y=(0, 0),
            milieu=milieu,
            place=surface_id,
            matter=marks if channels["visual"] else (),
            beside=moving_marks if can_witness_movement else (),
            pulse=pulse,
            handles=handles,
            sample=bounds,
        )

    @classmethod
    def build_room_heterogeneous_views(
        cls,
        world: dict[str, Any],
        actor: dict[str, Any],
        candidate_surfaces: Any,
        *,
        company_signs: tuple[str, ...] = (),
        include_rest_affordance: bool = False,
    ) -> dict[str, View]:
        """Build both non-field and canonically ordered Links room Views for WP-3."""
        aid = actor["id"]
        loc = world["positions"][aid]
        channels = cls.sensory_open(world, actor)
        if not (channels["visual"] or channels["auditory"]):
            raise ValueError("ACTOR_SENSORILY_CLOSED")

        surfaces = world.get("dunya_surfaces", {})
        handle_names = []
        triples = []
        media_signs = []
        op_heads: dict[str, str] = {}
        # Sort surface IDs canonically before building deterministic Links transitions
        present_sids = [sid for sid in candidate_surfaces if surfaces[sid].get("site", loc) == loc]
        for sid in sorted(set(present_sids)):
            surf = surfaces[sid]
            handle_names.append(f"engage:{sid}")
            media_signs.append(surf["medium"])
            if surf["medium"] == "linen":
                op = f"+{int(surf.get('step_hint', 4))}"
                src = op_heads.get(op, "hub")
                dst = f"cloth:{sid}"
                triples.append((src, op, dst))
                op_heads[op] = dst
            elif surf["medium"] == "graphite":
                for op, tag in (("+10/-10", "page10"), ("+1/-1", "page1")):
                    src = op_heads.get(op, "hub")
                    dst = f"{tag}:{sid}"
                    triples.append((src, op, dst))
                    op_heads[op] = dst
        if include_rest_affordance:
            handle_names.append("engage:rest_mat")
            triples.append(("hub", "+rest", "rest:mat"))

        milieu = cls.accessible_public_cues(
            world,
            actor,
            extra_physical_signs=tuple(media_signs) + tuple(company_signs),
        )
        non_field = View(
            x=(0, 1, 0, 2),
            y=(0, 2, 1, 3),
            milieu=milieu,
            place=f"{loc}:non_field",
            handles=canonical_words(handle_names),
            sample=(),
        )
        links_sample = canonical_links_sample("hub", triples)
        links_view = View(
            x=(0, 0),
            y=(0, 0),
            milieu=milieu,
            place=f"{loc}:field",
            handles=("hub",),
            sample=links_sample,
        )
        return {"non_field": non_field, "links_field": links_view}


class SituationAuditor:
    """Instruments WP-1, 4-field WP-2, and WP-3 without mutating frozen Participant."""

    @staticmethod
    def _local_walk_signature(v: View) -> tuple[Any, ...]:
        space = field(v)
        if space is None:
            return ()
        probe_ops = ("+1", "+4", "+5/-5", "+10/-10", "+1/-1")
        reachable = []
        for op in probe_ops:
            if space.accepts(op):
                reachable.append((op, walk(space, space.origin, (op,))))
        return tuple(reachable)

    @classmethod
    def audit_wp1(cls, participant: Any, v: View) -> dict[str, Any]:
        sig = cls._local_walk_signature(v)
        drifted_refs = []
        if sig:
            for r in participant.germ.history.values():
                if r.view.place == v.place and r.view.sample != v.sample:
                    if cls._local_walk_signature(r.view) == sig:
                        drifted_refs.append(r.ref)
        return {
            "flag": "WP1_SAMPLE_DRIFT_WITHOUT_LOCAL_GRAPH_CHANGE" if drifted_refs else "OK",
            "drifted_against_refs": drifted_refs,
            "place": v.place,
            "sample": list(v.sample),
        }

    @staticmethod
    def audit_wp2(participant: Any, v: View, attempt: Any) -> dict[str, Any]:
        """Astra High 4-field WP-2 instrumentation distinguishing cue ambiguity from final ties."""
        g = participant.germ
        m = attempt.motion
        via = m.via
        rivals = m.rivals
        live_courses = [
            x for x in rivals if x and not any(g.centers[k].excludes(v, x) for k in via)
        ]
        ambiguous_by_course: dict[str, bool] = {}
        conjunction_present_by_course: dict[str, bool] = {}

        if len(live_courses) > 1:
            past: dict[tuple[str, ...], list[int]] = {x: [] for x in live_courses}
            for i in sorted({j for k in via for j in g.centers[k].exercise}):
                a = g.history[i]
                if (
                    a.issued in past
                    and len(a.motion.contenders) < 2
                    and a.view.place == v.place
                    and a.view.sample == v.sample
                ):
                    past[a.issued].append(i)
            if all(past.values()):
                for x in live_courses:
                    key = " ".join(x)
                    common_cues = set.intersection(*(set(g.history[i].view.milieu) for i in past[x]))
                    others = [g.history[i].view.milieu for y in past if y != x for i in past[y]]
                    other_union = set().union(*others) if others else set()
                    diff_conj = common_cues - other_union
                    conjunction_present_by_course[key] = bool(diff_conj) and diff_conj <= set(v.milieu)

                    is_ambig = False
                    for n in range(1, min(3, len(common_cues)) + 1):
                        fits = [
                            s
                            for s in combinations(sorted(common_cues), n)
                            if all(not set(s) <= set(c) for c in others)
                        ]
                        if fits:
                            is_ambig = len(fits) > 1 and separate(common_cues, others) == ()
                            break
                    ambiguous_by_course[key] = is_ambig

        contender_count = len(m.contenders)
        if attempt.proposal is not None or m.orientation is not None:
            resolution = "orient_resolved"
        elif contender_count == 1:
            resolution = "unique_course"
        elif contender_count > 1:
            resolution = "shared_beginning_rivalry"
        else:
            resolution = "no_contenders"

        return {
            "course_cue_derivation_ambiguous": ambiguous_by_course,
            "historical_conjunction_present": conjunction_present_by_course,
            "surviving_precedence_contenders": contender_count,
            "final_resolution_state": resolution,
        }

    @staticmethod
    def audit_wp3(
        participant: Any,
        non_field_view: View,
        links_view: View,
    ) -> dict[str, Any]:
        """Probe frozen Participant's two-regime behavior on simultaneous heterogeneous surfaces."""
        clone = participant.replay(participant.log)
        nf_routes = list(clone.germ.routes(non_field_view))
        nf_attempt = clone.prepare(non_field_view)

        lk_routes = list(clone.germ.routes(links_view))
        lk_attempt = clone.prepare(links_view)
        practical_options = []
        if len(lk_attempt.motion.contenders) > 1 and lk_attempt.motion.effort:
            from germ import Result  # type: ignore

            clone.settle(lk_attempt, Result(True, (0, 0, 0)))
            pkt = clone.packet()
            if pkt is not None:
                practical_options = pkt.get("practical_options", [])

        boundary_hit = (
            len(nf_routes) == 0
            and len(lk_routes) >= 2
            and len(lk_attempt.motion.contenders) >= 2
            and len(practical_options) == 0
        )
        return {
            "non_field_routes": nf_routes,
            "non_field_issued": list(nf_attempt.words),
            "links_routes": lk_routes,
            "links_contenders": [list(c) for c in lk_attempt.motion.contenders],
            "links_shared_start": list(lk_attempt.words),
            "packet_practical_options_count": len(practical_options),
            "flag": "WP3_HETEROGENEOUS_SURFACE_BOUNDARY" if boundary_hit else "RESOLVED_WITHIN_FROZEN_KERNEL",
            "view_digest_inputs": {
                "non_field": asdict(non_field_view),
                "links_field": asdict(links_view),
            },
        }
