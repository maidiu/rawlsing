"""Pass 3.1 Remont Multi-Actor EncounterPlannerP3, CookoutShelter Polyphony, & Scarce-Provision Halving Solidarity.

Zero crusty psychodynamics monolith import (Fix B2-f, Seam 5, Law L14, AD-12, Remont 6.5b).
"""
from dataclasses import asdict

from astra_engage_iii import ParticipantP3, kappa_toward
from germ import Result, View, Words, digest
from um_sorok_organism.types import Attempt as NativeAttempt

INTENT = 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'


class EncounterPlannerP3:
    """Closes Pass 2 JOINT_RESPONSE_UNRESOLVED with strictly actor-isolated coactor planning (AD-12)."""

    def __init__(self, loader_fn):
        self._load = loader_fn

    @staticmethod
    def deliberate(p, surfaces):
        from astra_engage_iii import SituationP3
        room = SituationP3(tuple(surfaces))
        return room, p.engage(room)

    def plan_coactor(self, request: NativeAttempt, world: dict, actors: dict) -> NativeAttempt:
        target_id = request.target or (
            request.practical_selection.get('world_request', {}).get('addressed_party_ref')
            if isinstance(request.practical_selection, dict)
            else None
        )
        if not target_id or target_id not in actors:
            raise ValueError('ADDRESSED_COACTOR_MISSING')
        co_actor = actors[target_id]
        p_co: ParticipantP3 = self._load(co_actor)
        loc = world['positions'].get(target_id, co_actor.get('location', 'home'))
        same_site = world['positions'].get(request.actor) == loc
        kappa = kappa_toward(p_co.somatic, request.actor)
        v_req = View((), (), (f'from:{request.actor}', f'act:{request.action}'), f'{loc}:encounter')
        co_closed = any(c.closed(v_req) for c in p_co.germ.centers.values())

        if not same_site or co_actor['body'].get('rest', 0.8) < 0.15:
            chosen_act = 'WAIT'
        elif co_closed or kappa < 0.0:
            chosen_act = 'WAIT'
        elif kappa >= 0.15:
            chosen_act = 'CARE' if request.action in ('CARE', 'SING', 'WORK', 'PRACTICE') else 'WAIT'
        else:
            chosen_act = 'WAIT'

        return NativeAttempt(
            target_id,
            chosen_act,
            target=request.actor if chosen_act == 'CARE' else None,
            intention=INTENT,
            practical_selection=(
                {'world_request': {'addressed_party_ref': request.actor}, 'posture': 'JOIN'}
                if chosen_act == 'CARE'
                else {'posture': 'REFUSE' if (co_closed or kappa < 0.0) else 'NEUTRAL_NONPARTICIPATION'}
            ),
            scene_hash=digest(asdict(v_req)),
        )

    @staticmethod
    def settle_cookout_shelter(
        world: dict,
        actors: dict,
        participants_by_id: dict[str, ParticipantP3],
        site: str,
        voices: dict[str, Words],
    ) -> dict:
        """Seam 5 & Law L14: polyphonic communal synchrony (+12.00 mmHg pain buffer) with zero forced ideological convergence."""
        present = [aid for aid in voices if aid in actors and world['positions'].get(aid) == site]
        if len(present) < 2:
            raise ValueError('COOKOUT_REQUIRES_SHARED_PRESENCE')
        distinct_stances: dict[str, Words] = {}
        pain_relief_applied: dict[str, tuple[float, float]] = {}
        world.setdefault('communal_synchrony', {})[site] = 0.85

        for aid in present:
            actor = actors[aid]
            p = participants_by_id[aid]
            utterance = tuple(voices[aid])
            distinct_stances[aid] = utterance
            before_pain = float(actor['body'].get('pain', 0.10))
            after_pain = round(max(0.0, before_pain - 0.12), 5)
            before_comfort = float(actor['body'].get('comfort', 0.50))
            after_comfort = round(min(1.0, before_comfort + 0.12), 5)
            actor['body']['pain'] = after_pain
            actor['body']['comfort'] = after_comfort
            pain_relief_applied[aid] = (before_pain, after_pain)

            other_tokens = tuple(tok for oid, words in sorted(voices.items()) if oid != aid for tok in words)
            v = View(
                (0, 2, 0, 2),
                (0, 1, 2, 3),
                ('cookout_shelter', 'shared_table_synchrony'),
                f'{site}:cookout_table',
                matter=other_tokens,
                beside=utterance,
            )
            att = p.prepare(v)
            p.settle(
                att,
                Result(
                    False,
                    (int(round(before_pain * 100)), int(round(before_pain * 100)), int(round(after_pain * 100))),
                    (),
                    (('comfort', int(round(before_comfort * 1000)), int(round(after_comfort * 1000))),),
                ),
            )
            for oid in present:
                if oid != aid:
                    cur = p.somatic.co_subjectivity.get(oid, p.somatic.baseline_human_kappa)
                    p.somatic.co_subjectivity[oid] = round(min(0.95, cur + 0.15), 4)

        return {
            'site': site,
            'participants': sorted(present),
            'distinct_voice_count': len(set(distinct_stances.values())),
            'ideological_convergence_forced': False,
            'synchrony_buffer_mmhg_equiv': 12.0,
            'pain_relief': pain_relief_applied,
        }

    @staticmethod
    def settle_scarce_sharing_solidarity(
        world: dict,
        actors: dict,
        participants_by_id: dict[str, ParticipantP3],
        giver_id: str,
        receiver_id: str,
        *,
        giver_center_id: int,
        receiver_center_id: int | None = None,
        shared_nutrition_delta: float,
        shared_words: Words = ('halve_ration', 'stand_together'),
        giver_cushion_before: float = 0.50,
    ) -> dict:
        """Remont 6.5b: DUNYĀ bodily scarce-ration halving fusing Tip -> Body -> Turbo-Charged RŪḤ across both subjects."""
        if giver_id == receiver_id or participants_by_id[giver_id] is participants_by_id[receiver_id]:
            raise ValueError('SELF_TRANSFER')
        site = world['positions'].get(giver_id)
        if not site or world['positions'].get(receiver_id) != site:
            raise ValueError('SCARCE_SHARING_REQUIRES_CO_PRESENCE')
        giver = actors[giver_id]
        receiver = actors[receiver_id]
        p_g = participants_by_id[giver_id]
        p_r = participants_by_id[receiver_id]

        g_nut_before = float(giver['body'].get('nutrition', 0.50))
        r_nut_before = float(receiver['body'].get('nutrition', 0.30))
        if shared_nutrition_delta <= 0.0 or shared_nutrition_delta >= g_nut_before:
            raise ValueError('INVALID_NUTRITION_SHARE')

        if (not 0 < shared_nutrition_delta <= min(g_nut_before - .02, 1 - r_nut_before)
                or round(shared_nutrition_delta,5) != shared_nutrition_delta
                or giver_center_id not in p_g.germ.centers):
            raise ValueError('NONCONSERVING_TRANSFER')
        giver['body']['nutrition'] = round(g_nut_before - shared_nutrition_delta,5)
        receiver['body']['nutrition'] = round(min(1.0, r_nut_before + shared_nutrition_delta), 5)

        rec_g = p_g.settle_embodied_solidarity_sharing(
            giver_center_id,
            receiver_id,
            place=site,
            shared_words=shared_words,
            reserve_before=g_nut_before,
            shared_delta=shared_nutrition_delta,
            insulating_cushion_before=giver_cushion_before,
        )
        r_kappa = round(
            min(0.98, kappa_toward(p_r.somatic, giver_id) + 0.16 * rec_g.scarcity_multiplier * (shared_nutrition_delta / g_nut_before)),
            4,
        )
        p_r.somatic.co_subjectivity[giver_id] = r_kappa
        if receiver_center_id is not None and receiver_center_id in p_r.germ.centers:
            v_rec = View((), (), ('received_shared_provision', giver_id), f'{site}:shared_provision', matter=tuple(shared_words))
            r_rec = p_r.settle(
                p_r.prepare(v_rec),
                Result(
                    False,
                    (0, 0, 0),
                    (),
                    (('nutrition', int(round(r_nut_before * 1000)), int(round(receiver['body']['nutrition'] * 1000))),),
                ),
                co_actor_id=giver_id,
            )
            p_r.germ.link_centers(
                receiver_center_id,
                receiver_center_id,
                'SUPPORTS',
                r_rec.ref,
                mass_minutes=180 + rec_g.root_mass_forged // 2,
            )
        world.setdefault('communal_synchrony', {})[site] = round(
            min(0.98, float(world.get('communal_synchrony', {}).get(site, 0.50)) + 0.25),
            4,
        )
        return {
            'site': site,
            'giver': giver_id,
            'receiver': receiver_id,
            'giver_nutrition_after': giver['body']['nutrition'],
            'receiver_nutrition_after': receiver['body']['nutrition'],
            'scarcity_multiplier': rec_g.scarcity_multiplier,
            'root_mass_forged': rec_g.root_mass_forged,
            'giver_kappa_after': rec_g.kappa_after,
            'receiver_kappa_after': r_kappa,
            'giver_cushion_after': rec_g.cushion_after,
        }


__all__ = ['EncounterPlannerP3']
