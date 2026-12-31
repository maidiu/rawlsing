"""Pass 3.1 Remont Unified Adult Abduction & Single Constitution Compiler (U5, Astra Omission VI, Contract 1, Laws L14/L15).

Compiles C89 bounded_adult_history and ParticipantP3 in ONE unified pass with zero shadow participant_curriculum loops,
zero invented daily receipts, zero survey-key leaks, and zero parents/historical_parent_bridge monolith imports.
"""
from copy import deepcopy
from pathlib import Path

from astra_engage_iii import ParticipantP3
from fixture import view as r102_view
from germ import Result
from um_sorok_organism.blind_parent_probes import actor_evidence_roster
from um_sorok_organism.bounded_adult_history import (
    fictional_adult_practice_sources,
    install_historical_organization,
    issued_practice_alternatives,
)
from um_sorok_organism.originary_world import (
    POLICY as ORIGINARY_POLICY,
    prepare_originary_world,
)
from um_sorok_organism.types import adult

from .ledger import AUTH
from .organism_p3 import enforce_existential_and_kappa_floors, map_native_links_to_roots
from .runtime import DunyaPass3Runtime, load_p3, save_p3
from .semantic_p3 import Contract1FieldAbducer


def make_setting_spec_p3(actor_sites: dict[str, str]) -> dict:
    return {
        'policy': ORIGINARY_POLICY,
        'source_ref': 'SOURCEFREE_SYNTHETIC_POLYPHONIC_SETTING_R3',
        'sites': {
            'home': {
                'source_ref': 'SITE_HOME_R3',
                'historical_premise': 'Shared domestic quarters with household food table.',
                'opening': {
                    'food': 10,
                    'stock': 6,
                    'access': 'public',
                    'shared_household_food': True,
                    'provisioning_rule': 'PROPORTIONAL_DECLARED_CLAIMS_R1',
                },
            },
            'workshop': {
                'source_ref': 'SITE_WORKSHOP_R3',
                'historical_premise': 'District craft and piece-tallying workshop.',
                'opening': {'food': 6, 'stock': 12, 'access': 'public', 'food_price': 1.0},
            },
        },
        'adult_locations': dict(actor_sites),
        'opening_accounts': {aid: 24.0 for aid in actor_sites},
        'opening_holdings': {aid: 2 for aid in actor_sites},
    }


def compile_unified_adult_constitution(
    actor_id: str,
    age_days: int,
    plan_payload: dict,
    constraints_spec: dict,
    survey_answers: dict,
    source_grade: str = 'QUALIFIED_ABDUCTIVE_HYPOTHESIS',
    *,
    opening_site: str = 'home',
    dunya_envelope: dict | None = None,
) -> tuple[dict, ParticipantP3]:
    """U5: single unified compiler populating C89 bounded practice periods AND ParticipantP3 centers/periods/roots."""
    issued_constraints = issued_practice_alternatives(constraints_spec, age_days)
    packet = {
        'historical_organization_mode': 'BOUNDED_FICTIONAL_BACKFILL',
        'issued_practice_constraints': issued_constraints,
    }
    if dunya_envelope is not None:
        packet['dunya_envelope'] = deepcopy(dunya_envelope)
    expanded = Contract1FieldAbducer.validate_and_expand(packet, plan_payload, survey_answers)
    actor = adult(actor_id, actor_id, location=opening_site, age_days=age_days)
    install_historical_organization(actor, expanded, issued_constraints, survey_answers, source_grade)

    p = ParticipantP3()
    care_periods = sum(
        1
        for per in expanded['historical_organization']['periods']
        if per['start_age_day'] < 12 * 365
    )
    enforce_existential_and_kappa_floors(actor, p.somatic, care_periods=max(2, care_periods))

    periods_by_id = {per['id']: per for per in expanded['historical_organization']['periods']}
    form_to_center: dict[str, tuple[int, int]] = {}
    surfaces = ('hall', 'weave', 'play', 'brass')

    for f_idx, fm in enumerate(expanded['historical_organization']['formations']):
        form = fm['form']
        fid = form['id']
        cues = tuple(sorted(str(x) for x in form.get('cues', ())))
        obj_tok = str(form['object']).strip().replace(' ', '_')
        op_toks = tuple(sorted(str(x).lower() for x in form.get('enables', ()))) or ('attend',)
        phrase = (obj_tok, *op_toks)
        place = sorted(form['scope']['locations'])[0] + ':' + fid

        prior_centers = set(p.germ.centers)
        anchor_ref = None
        surf_a = surfaces[(2 * f_idx) % len(surfaces)]
        surf_b = surfaces[(2 * f_idx + 1) % len(surfaces)]
        for call_idx, call_tok in enumerate((f'{fid}_c1', f'{fid}_c2')):
            p.settle(
                p.prepare(r102_view(surf_a, place, pulse=(call_tok,), handles=(call_tok,), milieu=cues)),
                Result(True, (0, 0, 0)),
            )
            rec = p.settle(
                p.prepare(
                    r102_view(
                        surf_b if call_idx == 0 else surf_a,
                        place,
                        matter=(call_tok, *phrase, call_tok),
                        beside=(call_tok,),
                        milieu=cues,
                    )
                ),
                Result(True, (0, 0, 0)),
            )
            anchor_ref = rec.ref
        new_centers = sorted(set(p.germ.centers) - prior_centers)
        if not new_centers or anchor_ref is None:
            raise AssertionError(f'UNIFIED_CENTER_COMPILATION_FAILED:{fid}')
        cid = new_centers[0]
        form_to_center[fid] = (cid, anchor_ref)

    map_native_links_to_roots(actor, p, {k: v[0] for k, v in form_to_center.items()})
    for fm in expanded['historical_organization']['formations']:
        fid = fm['form']['id']
        cid, anchor_ref = form_to_center[fid]
        for pref in fm['period_refs']:
            per = periods_by_id[pref]
            dose_days = (per['end_age_day'] - per['start_age_day']) * float(per['participation_fraction'])
            active_mins = max(180, min(3600, int(round(dose_days * 4))))
            sed_id = f'{fid}:{pref}'
            if sed_id not in p.germ.periods:
                p.sediment_period_p3(
                    sed_id,
                    cid,
                    anchor_ref,
                    active_mins,
                    root_mass_delta=max(90, active_mins // 4),
                    wear_delta_per_mille=min(40, active_mins // 120),
                )
    save_p3(actor, p)
    return actor, p


def build_participant_blind_interview_packet(actor: dict, question_ids: list[str]) -> dict:
    """ParticipantP3-native blind interview packet replacing crusty parents.py / historical_parent_bridge.py monoliths."""
    p = load_p3(actor)
    q_lower = {str(q).casefold() for q in question_ids}
    non_q_centers = {}
    for cid, c in sorted(p.germ.centers.items()):
        cues = tuple(sorted({tok for ref in c.members for tok in p.germ.history[ref].view.milieu}))
        if any(str(tok).casefold() in q_lower for tok in cues):
            continue
        non_q_centers[f'center_{cid}'] = {
            'center_id': cid,
            'milieu_cues': list(cues),
            'exercise_count': len(c.exercise),
        }
    lived_periods = [
        {'id': f'period_{i}', 'center': sed.center, 'active_minutes': sed.active_minutes}
        for i,sed in enumerate(p.germ.periods.values())
    ]
    root_bindings = [
        {'id': f'binding_{i}', 'kind': edge.kind, 'mass_minutes': edge.mass_minutes}
        for i,edge in enumerate(p.germ.roots.values())
    ]
    practice_sources = fictional_adult_practice_sources(actor)
    return {
        'question_ids': list(question_ids),
        'actor': {
            'id': actor['id'],
            'source_measurement_answers_excluded': 'responses' not in actor and 'survey_answers' not in actor,
            'acquired_non_questionnaire_forms': non_q_centers,
            'activities': [{'id': f'activity_{i}', 'operation': row['operation']} for i,row in enumerate(practice_sources)],
            'experienced_participation': lived_periods,
            'functional_bindings': root_bindings,
        },
    }


def verify_zero_leak_blind_probe(actor: dict, survey_answers: dict, instrument: list[dict]) -> dict:
    """Proves ParticipantP3-native blind interview packet & evidence roster leak 0 survey question keys or target answers."""
    q_ids = [q['id'] for q in instrument]
    blind_pkt = build_participant_blind_interview_packet(actor, q_ids)
    roster = actor_evidence_roster(blind_pkt)
    q_keys = {str(k).casefold() for k in survey_answers}
    roster_text = repr((roster,blind_pkt['actor'])).casefold()
    def leaves(obj):
        if isinstance(obj, dict):
            for k,v in obj.items():
                yield from leaves(k)
                yield from leaves(v)
        elif isinstance(obj,(tuple,list)):
            for v in obj:
                yield from leaves(v)
        else:
            yield str(obj).casefold()
    if any(str(v).casefold() in set(leaves((roster,blind_pkt['actor'])))
           for v in survey_answers.values()):
        raise ValueError('BLIND_TARGET_VALUE')
    leaked = sorted(k for k in q_keys if k in roster_text)
    if leaked or not blind_pkt['actor']['source_measurement_answers_excluded'] or not roster:
        raise AssertionError(f'BLIND_ROSTER_SURVEY_KEY_LEAK:{leaked}')
    return {
        'evidence_roster_count': len(roster),
        'leaked_survey_keys': leaked,
        'acquired_non_questionnaire_centers': len(blind_pkt['actor']['acquired_non_questionnaire_forms']),
    }


def persist_unified_cohort_ledger(db_path: Path, cohort: list[dict]) -> dict:
    if db_path.exists():
        db_path.unlink()
    actor_ids = sorted(a['id'] for a in cohort)
    actor_sites = {a['id']: a.get('location', 'home') for a in cohort}
    w = prepare_originary_world('w1', make_setting_spec_p3(actor_sites), actor_ids)
    w.update(
        engine_authority=AUTH,
        trays={},
        day=0,
        occupied={},
        dunya_surfaces={},
        portable_artifacts={},
        dunya_household={
            'free_minutes': {aid: 120 for aid in actor_ids},
            'purses_lbp': {aid: 2400 for aid in actor_ids},
            'house_account_lbp': 0,
            'claims': [],
            'terms': {
                aid.upper(): {'lag': 2, 'shares': [{'account': 'self', 'remainder': True}]}
                for aid in actor_ids
            },
            'machine_max_minutes': 120,
            'machine_minutes': 120,
            'cloth_stock_pieces': 10,
            'order_terms': {'minutes': 20, 'length': 12, 'fee': 3000},
            'piece_pin_gap': 4,
            'machine_object_id': 'OBJ-WORKSHOP-BENCH',
            'machine_owner': 'workshop_steward',
            'machine_access_actors': list(actor_ids),
            'rework_queue': [],
        },
    )
    rt = DunyaPass3Runtime(db_path)
    try:
        rt.ledger.initialize(deepcopy(w), [deepcopy(a) for a in sorted(cohort, key=lambda x: x['id'])])
        rep = rt.verify()
    finally:
        rt.close()
    return {'valid': rep['valid'], 'actor_ids': actor_ids}
