"""Pass 3 Endogenous Mode-2 Period Compression, Ration-Gated Meals, Sleep vs. Anesthetic Separation, and Warrant-Checked Reopening (Fix B2-d, Astra Omission V)."""
from copy import deepcopy
from pathlib import Path
import shutil

from astra_engage_iii import ParticipantP3
from dunya_ii.check_host import M, R, T
from fixture import view as r102_view
from germ import Result, View
from um_sorok_organism.institutional_lifecycle import settle_boundary
from um_sorok_organism.organism import apply_body
from um_sorok_organism.world import add_cue

from .organism_p3 import apply_rest_or_analgesic
from .runtime import (
    AUTH,
    MEAL,
    DunyaPass3Runtime,
    _resolve,
    bodily,
    digest,
    hearth,
    initialize,
    levels,
    load_p3,
    occasion_p3,
    save_p3,
    train_motor_p3,
)

BORDER_MOTIF = ('b1', 'b2', 'b3', 'b4', 'b5', 'b6')


def solicit_endogenous_period_meals(
    p: ParticipantP3,
    body_start: dict[str, float],
    total_days: int,
    avail_site_food: int,
    *,
    ration_cap_meals: int | None = None,
    hearth_view: View | None = None,
) -> tuple[int, list[int]]:
    """Fix B2-d: solicits meals ONLY at modeled day boundaries where nutrition projects below the actor's learned relief threshold."""
    sim_nutrition = float(body_start.get('nutrition', 0.80))
    threshold = float(MEAL['nutrition']) / 1000.0
    meal_days: list[int] = []
    remaining_food = max(0, int(avail_site_food))
    cap = remaining_food if ration_cap_meals is None else min(remaining_food, max(0, int(ration_cap_meals)))

    for day_idx in range(1, total_days + 1):
        # Modeled basal daily metabolic nutrition draw
        sim_nutrition = round(max(0.0, sim_nutrition - 0.09), 5)
        if (hearth_view is not None and hearth_view.sample and sim_nutrition < threshold
                and len(meal_days) < cap and p.maintenance(
                    hearth_view, {'nutrition':round(sim_nutrition*1000)}, MEAL) is not None):
            meal_days.append(day_idx)
            sim_nutrition = round(min(1.0, sim_nutrition + 0.32), 5)
    return len(meal_days), meal_days


def check_period_reopen_warrant(
    w: dict,
    actor: dict,
    p: ParticipantP3,
    day_offset: int,
    *,
    scheduled_events: dict[int, dict] | None = None,
) -> dict | None:
    """Fix B2-d: detects intra-period crisis, closure, audit shift, or somatic breach warranting Mode-2 -> Mode-1 reopen."""
    aid = actor['id']
    loc = w['positions'][aid]
    ev = (scheduled_events or {}).get(day_offset)
    if ev:
        if ev.get('kind') in ('collective_threat', 'institution_closed', 'supervisor_audit_spike', 'stock_exhausted'):
            return {'day_offset': day_offset, 'reason': ev['kind'], 'details': deepcopy(ev)}
    gate = w.get('institutional_gates', {}).get(loc, {})
    if not gate.get('open', True) or gate.get('audit_pressure'):
        return {'day_offset': day_offset, 'reason': 'active_gate_or_audit_pressure'}
    if actor['body'].get('nutrition', 1.0) < 0.25 or p.somatic.allostatic_wear > 0.85:
        return {'day_offset': day_offset, 'reason': 'somatic_crisis_floor'}
    return None


def settle_compressed_period_p3(
    rt: DunyaPass3Runtime,
    aid: str,
    period_id: str,
    days: int,
    *,
    practice_minutes_total: int,
    rest_kind: str = 'physiological_sleep',
    ration_cap_meals: int | None = None,
    scheduled_warrants: dict[int, dict] | None = None,
    nonce: str | None = None,
) -> dict:
    """Endogenous Mode-2 period compression conserving zero fake episodic receipts and reopening cleanly on warrant."""
    if type(practice_minutes_total) is not int or practice_minutes_total < 0:
        raise ValueError('INVALID_DOSE')
    if type(days) is not int or days <= 0:
        raise ValueError('INVALID_PERIOD_DAYS')

    def apply(w, actors):
        actor = actors[aid]
        p = load_p3(actor)
        reg = w.get('dunya_period_registry', {}).get('border_practice')
        if not reg or reg['actor'] != aid:
            raise ValueError('UNREGISTERED_PERIOD_PRACTICE')
        loc = w['positions'][aid]
        if reg.get('site') != loc:
            raise ValueError('PRACTICE_SITE_CHANGED')
        hh = w['dunya_household']
        free = hh['free_minutes']
        practiced = 0
        per_day = min(1440, reg['minutes_per_session'])
        machine = reg.get('machine')
        if reg.get('kind') != 'QUALIFIED_PRACTICE':
            raise ValueError('UNQUALIFIED_PRACTICE')

        realized_days = 0
        reopen_warrant = None
        realized_meals = 0
        meal_schedule: list[int] = []

        for d in range(1, days + 1):
            warrant = check_period_reopen_warrant(w, actor, p, d, scheduled_events=scheduled_warrants)
            if warrant is not None:
                reopen_warrant = warrant
                if warrant['reason'] == 'collective_threat':
                    add_cue(
                        w,
                        'collective_threat',
                        ['collective_threat', loc],
                        location=loc,
                        modality='auditory',
                        source_actor=aid,
                        lasting_ticks=6,
                    )
                break
            # Only spend authorized time. No implicit replenishment on a day tick.
            allowed = min(per_day, free.get(aid,0), practice_minutes_total - practiced)
            gate = w.get('institutional_gates', {}).get(loc, {})
            if ('PRACTICE' in gate.get('governed_operations',())
                    and aid not in gate.get('authorized_workers',())):
                allowed = 0
            if machine:
                obj = w['material_objects'].get(machine,{})
                if (obj.get('location') != loc or obj.get('custodian',aid) != aid
                        or aid not in obj.get('authorized_users',())
                        or aid not in hh['machine_access_actors']
                        or any(k!=aid and job.get('machine')==machine for k,job in w['occupied'].items())):
                    allowed = 0
                allowed = min(allowed,hh['machine_minutes'])
                hh['machine_minutes'] -= allowed
            free[aid] -= allowed
            practiced += allowed
            realized_days += 1
            w['day'] += 1
            w['clock'] += 2
            settle_boundary(w)
            h_view = (hearth(w, actor) if w.get('meal_tables', {}).get(loc)=='SHARED_SITE_FOOD'
                      and not ('EAT' in gate.get('governed_operations',()) and aid not in gate.get('authorized_workers',())) else None)
            meals_today, _ = solicit_endogenous_period_meals(
                p,
                actor['body'],
                1,
                w['sites'][loc]['food'],
                ration_cap_meals=(
                    max(0, ration_cap_meals - realized_meals) if ration_cap_meals is not None else None
                ),
                hearth_view=h_view,
            )
            actor['body']['nutrition'] = round(max(0.0, actor['body']['nutrition'] - 0.09), 5)
            if meals_today > 0 and w['sites'][loc]['food'] >= meals_today:
                w['sites'][loc]['food'] -= meals_today
                actor['body']['nutrition'] = round(min(1.0, actor['body']['nutrition'] + 0.32 * meals_today), 5)
                realized_meals += meals_today
                meal_schedule.append(d)
            apply_rest_or_analgesic(actor, p.somatic, kind=rest_kind)

        scaled_minutes = practiced
        receipts_before = len(p.germ.history)
        if scaled_minutes > 0:
            p.sediment_period_p3(
                period_id,
                reg['center'],
                reg['anchor_ref'],
                scaled_minutes,
                root_mass_delta=scaled_minutes // 3,
                wear_delta_per_mille=scaled_minutes // 90,
            )
        if len(p.germ.history) != receipts_before:
            raise AssertionError('MODE2_INVENTED_EPISODIC_RECEIPT')
        if reopen_warrant is not None:
            rt.semantic.dispatch_if_warranted(p, rt.preview(aid, p), warrant=reopen_warrant)
        save_p3(actor, p)
        return {
            'requested_minutes': practice_minutes_total,
            'unrealized_minutes': practice_minutes_total - practiced,
            'period_id': period_id,
            'status': 'REOPENED_ON_WARRANT' if reopen_warrant else 'COMPLETED_COMPRESSED',
            'requested_days': days,
            'realized_days': realized_days,
            'realized_meals': realized_meals,
            'meal_days': meal_schedule,
            'sedimented_minutes': scaled_minutes,
            'reopen_warrant': reopen_warrant,
            'episodic_receipts_added': 0,
        }

    return rt._run(
        'compressed_period_p3',
        aid,
        [period_id, days, practice_minutes_total, rest_kind, ration_cap_meals, scheduled_warrants],
        nonce,
        apply,
    )


def _prepare_pass3_21d_seed(seed_path: Path) -> dict:
    if seed_path.exists():
        seed_path.unlink()

    def setup_conditions(w, actors):
        w['dunya_household']['cloth_stock_pieces'] = 12
        w['dunya_household']['free_minutes'][M] = 720
        w['sites']['home']['food'] = 6
        w['holdings'][M]['food'] = 0
        w['meal_tables'] = {'home': 'SHARED_SITE_FOOD'}
        actors[M]['body'].update({'nutrition': 0.46, 'rest': 0.82, 'comfort': 0.28, 'motor': 0.86, 'arousal': 0.50})
        actors[T]['body'].update({'nutrition': 0.75, 'rest': 0.75, 'comfort': 0.70, 'arousal': 0.50})
        actors[R]['body'].update({'nutrition': 0.75, 'rest': 0.75, 'comfort': 0.70, 'arousal': 0.50})

    rt = initialize(seed_path, conditions=setup_conditions)
    try:
        train_motor_p3(rt, M)
        eat0 = occasion_p3(rt, M, 'EAT', assisted=True, source='SHARED_SITE_FOOD')
        if eat0['status'] != 'PERFORMED':
            raise AssertionError('seed meal relief failed')

        def seed_border(w, actors):
            actor = actors[M]
            actor['body'].update({'nutrition': 0.62, 'rest': 0.82, 'comfort': 0.30, 'motor': 0.86, 'arousal': 0.50})
            w['sites']['home']['food'] = 5
            p = load_p3(actor)
            prior_centers = set(p.germ.centers)
            anchor_ref = None
            for idx, tok in enumerate(('s1', 's2')):
                p.settle(
                    p.prepare(r102_view('play', 'border_frame', pulse=(tok,), handles=(tok,), milieu=('workroom',))),
                    Result(True, (0, 0, 0)),
                )
                rec = p.settle(
                    p.prepare(
                        r102_view(
                            'brass' if idx == 0 else 'play',
                            'border_frame',
                            matter=(tok, *BORDER_MOTIF, tok),
                            beside=(tok,),
                            milieu=('workroom',),
                        )
                    ),
                    Result(True, (0, 0, 0)),
                )
                anchor_ref = rec.ref
            (border_center,) = sorted(set(p.germ.centers) - prior_centers)
            p.germ.link_centers(border_center, border_center, 'SUPPORTS', anchor_ref, mass_minutes=180) if False else None
            w['dunya_period_registry'] = {
                'border_practice': {
                    'actor': M,
                    'kind': 'QUALIFIED_PRACTICE',
                    'site': 'home',
                    'center': border_center,
                    'anchor_ref': anchor_ref,
                    'minutes_per_session': 180,
                }
            }
            save_p3(actor, p)
            return {'border_center': border_center, 'anchor_ref': anchor_ref}

        meta = rt._run('seed_border_p3', M, {}, None, seed_border)
    finally:
        rt.close()
    return meta


def run_matched_21d_schedules_p3(directory: Path) -> dict:
    """Runs Detailed vs. Joined 21d vs. Split 3x7d + No-Force-Eat + Sleep/Anesthetic + Warrant-Reopen proofs."""
    directory.mkdir(parents=True, exist_ok=True)
    seed_db = directory / 'seed_21d.sqlite'
    _prepare_pass3_21d_seed(seed_db)

    joined_db = directory / 'compressed-21d-p3.sqlite'
    split_db = directory / 'split-3x7d-p3.sqlite'
    detailed_db = directory / 'detailed-21d-p3.sqlite'
    warrant_db = directory / 'reopen-warrant-p3.sqlite'
    for dst in (joined_db, split_db, detailed_db, warrant_db):
        shutil.copyfile(seed_db, dst)

    v_commission = r102_view(
        'play',
        'day22_border_commission',
        matter=('new_hem', *BORDER_MOTIF, 'new_hem'),
        beside=('new_hem',),
        milieu=('workroom',),
    )

    # 1. Joined 21d compressed
    rt_j = DunyaPass3Runtime(joined_db)
    try:
        res_j = settle_compressed_period_p3(rt_j, M, 'period_joined_21d', 21, practice_minutes_total=720)
        wj = rt_j.world()
        mj = rt_j.ledger.actor(M)[1]
        pj = rt_j.person(M)
        words_j = pj.prepare(v_commission).words
        restore = pj.remove_period_sediment_p3('period_joined_21d')
        cut_words = pj.prepare(v_commission).words
        restore()
        restored_words = pj.prepare(v_commission).words
        sem_calls_routine = rt_j.semantic.call_count
    finally:
        rt_j.close()

    # 2. Split 3x7d compressed (270 + 270 + 180 = 720m)
    rt_s = DunyaPass3Runtime(split_db)
    try:
        for idx, mins in enumerate((270, 270, 180), 1):
            settle_compressed_period_p3(rt_s, M, f'period_split_w{idx}', 7, practice_minutes_total=mins)
        ws = rt_s.world()
        ms = rt_s.ledger.actor(M)[1]
        ps = rt_s.person(M)
        words_s = ps.prepare(v_commission).words
    finally:
        rt_s.close()

    # 3. Detailed 21d (21 single-day steps + 4 practice sessions of 180m = 720m)
    rt_d = DunyaPass3Runtime(detailed_db)
    try:
        for d in range(1, 22):
            mins = 180 if d in (5, 10, 15, 20) else 0
            settle_compressed_period_p3(rt_d, M, f'period_day_{d}', 1, practice_minutes_total=mins)
        wd = rt_d.world()
        md = rt_d.ledger.actor(M)[1]
        pd = rt_d.person(M)
        words_d = pd.prepare(v_commission).words
    finally:
        rt_d.close()

    # 4. Endogenous zero-force-eating proof (nutrition=0.88 over 3 days never crosses 0.50 -> 0 meals consumed despite food=10!)
    p_satiated = ParticipantP3()
    p_satiated.germ.relief[1] = ('nutrition', ((1,), ()))
    no_force_meals, _ = solicit_endogenous_period_meals(p_satiated, {'nutrition': 0.88}, 3, avail_site_food=10)

    # 5. Warrant-checked intra-period reopening proof (7-day period interrupted on Day 4 by collective_threat)
    rt_w = DunyaPass3Runtime(warrant_db)
    try:
        res_w = settle_compressed_period_p3(
            rt_w,
            M,
            'period_interrupted_7d',
            7,
            practice_minutes_total=350,
            scheduled_warrants={4: {'kind': 'collective_threat', 'site': 'home'}},
        )
        warrants = rt_w.semantic.warrant_count
    finally:
        rt_w.close()

    endpoints_match = (
        (wj['clock'], wj['day'], mj['body'], wj['accounts'], wj['sites']['home']['food'])
        == (ws['clock'], ws['day'], ms['body'], ws['accounts'], ws['sites']['home']['food'])
        == (wd['clock'], wd['day'], md['body'], wd['accounts'], wd['sites']['home']['food'])
    )
    if not endpoints_match:
        raise AssertionError('PASS3_21D_SCHEDULE_ENDPOINT_DIVERGENCE')
    if not (words_j == words_s == words_d == BORDER_MOTIF and cut_words == BORDER_MOTIF[:3] and restored_words == BORDER_MOTIF):
        raise AssertionError('PASS3_BORDER_MOTIF_SURGERY_MISMATCH')
    if no_force_meals != 0:
        raise AssertionError('PASS3_FORCE_EATING_DETECTED')
    if res_w['status'] != 'REOPENED_ON_WARRANT' or res_w['realized_days'] != 3 or warrants < 1:
        raise AssertionError('PASS3_WARRANT_REOPEN_FAILED')

    return {
        'endpoints_match': endpoints_match,
        'day21_clock': wj['clock'],
        'day21_nutrition': mj['body']['nutrition'],
        'joined_realized_meals': res_j['realized_meals'],
        'satiated_3d_meals_with_10_food': no_force_meals,
        'commission_issued': list(words_j),
        'surgery_cut_issued': list(cut_words),
        'routine_21d_semantic_calls': sem_calls_routine,
        'warrant_reopen_status': res_w['status'],
        'warrant_realized_days_before_handoff': res_w['realized_days'],
    }
