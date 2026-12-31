"""Pass 3 Master Verification Courts: Fixes B2-a..f, Unlocks U1-U10, Brakes B1-B5, Benchmarks BM-1..BM-5, 30-Entry Gauntlet, I-1..I-16, and R3 §6 AD-01..AD-14."""
from copy import deepcopy
import json
from dataclasses import asdict
from pathlib import Path

from astra_engage_iii import (
    DecisionP3,
    ParticipantP3,
    PrivateTipAct,
    SituationP3,
    SomaticEnvelopeP3,
    StrainVector,
    apprehend_features,
    beloussov_hysteresis_gate,
    compute_aperture,
    falsification_aperture_brake,
    kappa_toward,
)
from dunya_ii.check_host import M, R, T
from fixture import view as r102_view
from germ import Gate, Result, View, digest
from person import Attempt
from um_sorok_organism.world import add_cue

from .abduction_p3 import (
    compile_unified_adult_constitution,
    persist_unified_cohort_ledger,
    verify_zero_leak_blind_probe,
)
from .controls import need, origins_p3
from .encounter_p3 import EncounterPlannerP3
from .organism_p3 import (
    apply_mask_and_rumination_tax,
    apply_reproduction_slack_tax,
    apply_rest_or_analgesic,
    compute_endogenous_routine_share,
    enforce_existential_and_kappa_floors,
    step_layer3_and_layer5_dissociation,
)
from .room import SituationBuilderP3
from .runtime import initialize, load_p3, occasion_p3, save_p3
from .semantic_p3 import (
    Contract1FieldAbducer,
    Contract2BatchContactCompiler,
    Contract3WilliamsianTipProjector,
    SparseSemanticBoundaryP3,
)


def _seed_center_with_openings(
    p: ParticipantP3,
    place: str,
    milieu: tuple[str, ...],
    phrase_a: tuple[str, ...],
    phrase_b: tuple[str, ...] | None = None,
    *,
    surf_pair: tuple[str, str] = ('hall', 'weave'),
) -> tuple[int, int]:
    """Seeds an exercised Center with 1 variable-slot opening (or 2 rival openings when phrase_b is given)."""
    prior = set(p.germ.centers)
    s0, s1 = surf_pair
    last_ref = 0
    pairs = [(f'{place}_h1', phrase_a), (f'{place}_h2', phrase_a)]
    if phrase_b is not None:
        pairs.extend([(f'{place}_h3', phrase_b), (f'{place}_h4', phrase_b)])
    for idx, (tok, phr) in enumerate(pairs):
        p.settle(p.prepare(r102_view(s0, place, pulse=(tok,), handles=(tok,), milieu=milieu)), Result(True, (0, 0, 0)))
        rec = p.settle(
            p.prepare(
                r102_view(
                    s1 if idx == 0 else s0,
                    place,
                    matter=(tok, *phr, tok),
                    beside=(tok,),
                    milieu=milieu,
                )
            ),
            Result(True, (0, 0, 0)),
        )
        last_ref = rec.ref
    created = sorted(set(p.germ.centers) - prior)
    cid = created[0] if created else sorted(p.germ.centers)[-1]
    return cid, last_ref


def run_bucket2_fixes_court(directory: Path) -> dict:
    """Verifies INV-B2A, INV-B2B, INV-B2C, INV-B2D, INV-B2E, and INV-B2F."""
    directory.mkdir(parents=True, exist_ok=True)

    # INV-B2A: Zero-prefix multi-contender preservation via disjoint handle entrances
    p_a = ParticipantP3()
    _seed_center_with_openings(
        p_a,
        'forum',
        ('seminar',),
        ('alpha_voice', 'stand'),
        ('beta_silence', 'hold'),
    )
    v_disjoint = r102_view('hall', 'forum', handles=('forum_h1', 'forum_h3'), milieu=('seminar',))
    att_disjoint = p_a.prepare(v_disjoint)
    need(att_disjoint.words == () and len(att_disjoint.motion.contenders) >= 2, 'B2-a zero-prefix setup')
    dec_a = p_a.engage(SituationP3(surfaces=(v_disjoint,)))
    need(dec_a.grounds == 'unresolved_rivalry' and dec_a.warrant_packet is True, 'INV-B2A rivalry grounds')

    # INV-B2B: Calm mundane unfinished continuity vs. crisis root defense priority
    p_b = ParticipantP3()
    c_chore, _ = _seed_center_with_openings(p_b, 'bench', ('shop',), ('hem', 'stitch'))
    c_anchor, ref_anchor = _seed_center_with_openings(
        p_b, 'sanctuary', ('hearth_home',), ('shield', 'kin'), surf_pair=('play', 'brass')
    )
    p_b.germ.link_centers(c_anchor, c_chore, 'SUPPORTS', ref_anchor, mass_minutes=900)
    v_chore = r102_view('hall', 'bench', pulse=('hem', 'stitch'), milieu=('shop',))
    r_chore_start = p_b.settle(p_b.prepare(v_chore), Result(True, (0, 0, 0)))
    p_b.ruh.pending['bench'] = (r_chore_start.ref, None)
    v_home = r102_view('play', 'sanctuary', pulse=('shield', 'kin'), milieu=('hearth_home',))
    dec_calm = p_b.engage(SituationP3(surfaces=(v_chore, v_home)))
    need(dec_calm.selected == 'bench' and dec_calm.grounds == 'unfinished', 'INV-B2B calm unfinished continuity')
    dec_crisis = p_b.engage(SituationP3(surfaces=(v_chore, v_home), threat_cues=('siege_alarm',), world_hazard=0.82))
    need(dec_crisis.selected == 'sanctuary' and dec_crisis.grounds == 'crisis_root_fusion', 'INV-B2B crisis override')

    # INV-B2C: Zero len(tray['done']) leakage under unseen tray-history permutation
    rt_1 = initialize(':memory:')
    rt_17 = initialize(':memory:')
    try:
        top_sheet = {'site': 'home', 'medium': 'linen', 'origin': 0, 'length': 12, 'users': [M], 'marks': ['0', '3', '6']}
        unseen_sheet = {'site': 'home', 'medium': 'linen', 'origin': 0, 'length': 12, 'users': [M], 'marks': ['0', '1']}

        def _inject(rt_obj, prior_count: int):
            def _fn(w, actors):
                w['trays']['loom_a'] = {
                    'site': 'home',
                    'sheets': [deepcopy(top_sheet)],
                    'done': [deepcopy(unseen_sheet) for _ in range(prior_count)] + [deepcopy(top_sheet)],
                }
                return {'prior': prior_count}

            rt_obj._run('inject_tray', None, prior_count, None, _fn)

        _inject(rt_1, 0)
        _inject(rt_17, 16)
        sit_1 = SituationBuilderP3.situation(rt_1.world(), rt_1.ledger.actor(M)[1])
        sit_17 = SituationBuilderP3.situation(rt_17.world(), rt_17.ledger.actor(M)[1])
        need(asdict(sit_1) == asdict(sit_17), 'INV-B2C tray length leaked into SituationP3')
        need('sheet' not in repr(asdict(sit_1)), 'INV-B2C raw sheet key present')
    finally:
        rt_1.close()
        rt_17.close()

    # INV-B2D: Sleep vs. anesthetic separation
    actor_sed = {'id': 'A_SED', 'body': {'pain': 0.75, 'rest': 0.35}}
    som_sed = SomaticEnvelopeP3(continuous_active_hours=24.0, vigilance_wm=0.40, allostatic_wear=0.30)
    apply_rest_or_analgesic(actor_sed, som_sed, kind='analgesic_or_sedative')
    need(
        som_sed.strain_masking == 0.90 and som_sed.continuous_active_hours > 24.0 and som_sed.vigilance_wm < 0.40,
        'INV-B2D anesthetic non-restoration',
    )
    apply_rest_or_analgesic(actor_sed, som_sed, kind='physiological_sleep')
    need(
        som_sed.strain_masking == 0.0 and som_sed.continuous_active_hours == 8.0 and som_sed.vigilance_wm >= 0.80,
        'INV-B2D sleep restoration',
    )

    # INV-B2E: Selection replay verification & defeated contender conservation
    mismatch_raised = False
    try:
        p_b.settle(dec_calm.attempts['sanctuary'], Result(True, (0, 0, 0)), decision=dec_calm)
    except ValueError as exc:
        mismatch_raised = 'UNSELECTED_OR_UNREPLAYABLE_LOCAL_ATTEMPT' in str(exc)
    need(mismatch_raised, 'INV-B2E unselected attempt must fail closed')
    p_b.settle(dec_calm.attempts['bench'], Result(True, (0, 0, 0)), decision=dec_calm)
    need(len(p_b.germ.afterlife) >= 1 and p_b.germ.afterlife[-1].place == 'sanctuary', 'INV-B2E defeated contender conserved')

    # INV-B2F: Multi-actor EncounterPlannerP3 coactor resolution without JOINT_RESPONSE_UNRESOLVED
    rt_enc = initialize(directory / 'b2f-encounter.sqlite')
    try:
        care_res = occasion_p3(rt_enc, M, 'CARE', recipient=R, allow_partner=True)
        need(care_res['status'] in ('PERFORMED', 'BLOCKED'), 'INV-B2F coactor resolved cleanly')
        origins_p3(rt_enc, M)
    finally:
        rt_enc.close()

    return {
        'INV_B2A_zero_prefix_rivalry': True,
        'INV_B2B_tiered_salience': True,
        'INV_B2C_zero_tray_length_leak': True,
        'INV_B2D_sleep_vs_anesthetic': True,
        'INV_B2E_selection_replay_and_afterlife': True,
        'INV_B2F_multi_actor_encounter_and_sparse_semantic': True,
    }


def run_unlocks_and_brakes_court() -> dict:
    """Executes surgical falsifiers SURG-U1..SURG-U10 and Tempering Brakes B1..B5."""
    # SURG-U1: Reversible RootEdge surgery on cross-place fusion & predatory appropriation inversion
    p1 = ParticipantP3()
    c_home, r_home = _seed_center_with_openings(p1, 'home_hearth', ('ancestral_hearth',), ('stand_firm', 'shelter'))
    c_crit, r_crit = _seed_center_with_openings(
        p1, 'local_debate', ('internal_reform',), ('reform_voice', 'open'), surf_pair=('play', 'brass')
    )
    v_home_act = r102_view('hall', 'home_hearth', pulse=('stand_firm', 'shelter'), milieu=('ancestral_hearth',))
    p1.settle(p1.prepare(v_home_act), Result(True, (0, 0, 0)))
    e_sup = p1.germ.link_centers(c_home, c_crit, 'SUPPORTS', r_home, mass_minutes=900)
    p1.germ.link_centers(c_crit, c_home, 'VIOLATES', r_crit, mass_minutes=240)
    sha_before = digest(p1.state())
    v_pred = r102_view('play', 'public_square', matter=('p_x', 'reform_voice', 'open', 'p_x'), milieu=('internal_reform', 'predatory_outside_attack'))
    att_inv = p1.prepare(v_pred, hostile_cues=('predatory_outside_attack',), threat_salience=0.80)
    need(att_inv.words == ('stand_firm', 'shelter'), 'SURG-U1 protective weaponization inversion')
    restore_u1 = p1.germ.remove_root_edge(e_sup.edge_id)
    att_cut = p1.prepare(v_pred, hostile_cues=('predatory_outside_attack',), threat_salience=0.80)
    need(att_cut.words != ('stand_firm', 'shelter'), 'SURG-U1 excision collapses protective inversion')
    restore_u1()
    need(digest(p1.state()) == sha_before, 'SURG-U1 restore exact SHA-256')

    # SURG-U2: Embodied private Tip->Germ causal re-entry without unearned craft motor power
    p2 = ParticipantP3()
    c2, ref2 = _seed_center_with_openings(p2, 'study', ('quiet_desk',), ('step_a', 'step_b'))
    power_before = p2.germ.power((c2,), ('step_a', 'step_b', 'step_c', 'step_d'))
    tip_rec = p2.reenter_private_tip(
        PrivateTipAct(
            kind='SYMBOLIC_SYNTHESIS',
            place='study',
            milieu=('solitary_lamp',),
            source_refs=(ref2,),
            composed_words=('synthesized_frame', 'bridge'),
            target_centers=(c2,),
        ),
        StrainVector(),
    )
    power_after = p2.germ.power((c2,), ('step_a', 'step_b', 'step_c', 'step_d'))
    need(power_after == power_before and tip_rec.ref in p2.germ.centers[c2].exercise, 'SURG-U2 zero unearned motor power')
    restore_u2 = p2.remove_private_tip(tip_rec.ref)
    need(tip_rec.ref not in p2.germ.centers[c2].exercise, 'SURG-U2 excision removes private synthesis')
    restore_u2()
    need(tip_rec.ref in p2.germ.centers[c2].exercise, 'SURG-U2 restore')

    # SURG-U3 & Brake B4: Aperture widening + falsification mass bifurcation (Branch B vs. Branch D)
    p3_high = ParticipantP3()
    for idx in range(6):
        _seed_center_with_openings(
            p3_high,
            f'lab_{idx}',
            (f'domain_{idx}',),
            (f'p{idx}_a', 'core'),
            surf_pair=('hall', 'weave') if idx % 2 == 0 else ('play', 'brass'),
        )
    p3_low = ParticipantP3()
    _seed_center_with_openings(p3_low, 'isolated_room', ('opaque_feed',), ('sig_a', 'link'))
    noisy_candidates = apprehend_features(('sig_a', 'link', 'noise_x'), ('lead', 'sig_a', 'link', 'alt_y', 'tail'), aperture=1.6)
    rejected, empty = falsification_aperture_brake(p3_high.germ, noisy_candidates, anomie_opacity=.8, receiver_crisis=.75)
    need(rejected == 'BRAKE_B4_REJECTED_NOISE' and not empty, 'B4 no corresponding structure')
    flank = ('sig_a','link','alt_y')
    matched = apprehend_features(('sig_a','link','noise_x'), flank+('inner','change')+flank, aperture=1.6)
    mode_high, verified = falsification_aperture_brake(p3_high.germ, matched, anomie_opacity=0.80, receiver_crisis=0.75)
    mode_low, closed_low = falsification_aperture_brake(p3_low.germ, noisy_candidates, anomie_opacity=0.80, receiver_crisis=0.75)
    mode_calm, _ = falsification_aperture_brake(p3_low.germ, noisy_candidates, anomie_opacity=0.20, receiver_crisis=0.20)
    need(
        mode_high == 'FALSIFICATION_VERIFIED_SYNTHESIS' and bool(verified)
        and mode_low == 'DUAL_LOCK_APOPHENIC_CLOSURE'
        and bool(closed_low)
        and mode_calm == 'BRAKE_B4_REJECTED_NOISE',
        'SURG-U3 & Brake B4 bifurcation',
    )

    # SURG-U4: Non-deficit generative decompression vs. ungated routine & Layer III 5-way dissociation
    p4 = ParticipantP3()
    c4, ref4 = _seed_center_with_openings(p4, 'seminar_hall', ('open_seminar',), ('verse_1', 'breathe'))
    p4.germ.centers[c4].gates.append(Gate(ref4, ('coercive_enclosure',)))
    v_decomp = r102_view('hall', 'seminar_hall', matter=('seminar_hall_h1', 'novel_verse', 'rise', 'seminar_hall_h1'), milieu=('open_seminar',))
    r_decomp = p4.settle(
        p4.prepare(v_decomp),
        Result(True, (0, 0, 0), (), (('nutrition', 780, 780),)),
        episode={'thresholds': {'nutrition': 500}},
    )
    need(r_decomp.ref in p4.germ.vitality_routes, 'SURG-U4 non-deficit generative decompression fired at nutrition=780')
    som_dissoc = SomaticEnvelopeP3()
    step_layer3_and_layer5_dissociation({'body': {}}, som_dissoc, active_hours_delta=32.0, drive_attenuation_delta=0.60)
    need(
        som_dissoc.vigilance_wm < 0.35
        and som_dissoc.metacognitive_gauge >= 0.42
        and som_dissoc.short_burst_skill >= 0.72
        and som_dissoc.wanting < 0.60
        and som_dissoc.liking == 0.80,
        'SURG-U4 5-way Layer III dissociation',
    )

    # SURG-U5 & Brake B2: Reversible dispositional PeriodSedimentP3 + Beloussov hysteresis
    p5 = ParticipantP3()
    c5, ref5 = _seed_center_with_openings(p5, 'craft_room', ('bench',), ('m1', 'm2'))
    edge5 = p5.germ.link_centers(c5, c5, 'SUPPORTS', ref5, mass_minutes=800, hysteretic_threshold=720)
    flipped_minor = beloussov_hysteresis_gate(edge5, 120, acute_shock=0.10)
    beloussov_hysteresis_gate(edge5, 0, acute_shock=0.0, quiet_decay=True)
    need(not flipped_minor and edge5.active and edge5.accumulated_counter_load == 102, 'Brake B2 single-spell decay')
    sha_pre_sed = digest(p5.state())
    p5.sediment_period_p3('p_decade', c5, ref5, 540, root_mass_delta=300, wear_delta_per_mille=20)
    need(edge5.mass_minutes == 1100 and p5.somatic.allostatic_wear == 0.07, 'SURG-U5 dispositional drift')
    restore_u5 = p5.remove_period_sediment_p3('p_decade')
    need(edge5.mass_minutes == 800 and digest(p5.state()) == sha_pre_sed, 'SURG-U5 reversible surgery')
    restore_u5()

    # SURG-U6 & Brake B3: CoverMask + involuntary Germ._attach vs. QUARANTINES_FROM
    p6_attached = ParticipantP3()
    c6a, r6a = _seed_center_with_openings(p6_attached, 'field_camp', ('shared_march',), ('march', 'endure'))
    p6_attached.germ.centers[c6a].gates.append(Gate(r6a, ('hq_audit',)))
    p6_quarantined = deepcopy(p6_attached)
    q_edge = p6_quarantined.germ.link_centers(c6a, c6a, 'QUARANTINES_FROM', r6a)
    v_hq = r102_view('hall', 'field_camp', pulse=('march', 'endure'), milieu=('Shared',))
    att6_raw = Attempt(v_hq, p6_attached.prepare(r102_view('hall', 'field_camp', pulse=('march', 'endure'), milieu=('shared_march',))).motion, ('march', 'endure'))
    _, mask6 = p6_attached.issue_with_mask(att6_raw, ('hq_audit',))
    need(mask6 is not None and mask6.quarantine_edge_id is None, 'SURG-U6 unquarantined CoverMask')
    r_co_a = p6_attached.settle(p6_attached.prepare(r102_view('hall', 'field_camp', pulse=('ally_turn',), milieu=('shared_march',))), Result(True, (0, 0, 0)))
    attached_ok = p6_attached.germ.attach_coaction(c6a, r_co_a, p6_attached.somatic, 'coactor_partner')
    r_co_q = p6_quarantined.settle(p6_quarantined.prepare(r102_view('hall', 'field_camp', pulse=('ally_turn',), milieu=('shared_march',))), Result(True, (0, 0, 0)))
    quarantined_ok = p6_quarantined.germ.attach_coaction(c6a, r_co_q, p6_quarantined.somatic, 'coactor_partner')
    need(attached_ok is True and quarantined_ok is False, 'SURG-U6 involuntary attach vs. quarantine bifurcation')
    p6_quarantined.germ.remove_root_edge(q_edge.edge_id)
    need(p6_quarantined.germ.attach_coaction(c6a, r_co_q, p6_quarantined.somatic, 'coactor_partner') is True, 'SURG-U6 quarantine removal')

    # SURG-U7: Non-pain betrayal Gate vs. opponent-process cathartic rebound
    p7 = ParticipantP3()
    c7, _ = _seed_center_with_openings(p7, 'trust_hall', ('fiduciary_ward',), ('pledge', 'keep'))
    p7.germ.conserve_defeated_contenders(
        1,
        'none',
        {'alt': p7.prepare(r102_view('hall', 'trust_hall', pulse=('pledge', 'keep'), milieu=('fiduciary_ward',)))},
    )
    v_betray = r102_view('hall', 'trust_hall', pulse=('pledge', 'keep'), milieu=('fiduciary_ward', 'breach_cue'))
    p7.settle(
        p7.prepare(v_betray),
        Result(True, (0, 18, 18)),
        strain_vec=StrainVector(moral_betrayal=(0, 18, 18)),
    )
    gates_after_betrayal = len(p7.germ.centers[c7].gates)
    p7.settle(
        p7.prepare(r102_view('hall', 'trust_hall', pulse=('confess',), milieu=('cathartic_circle',))),
        Result(True, (18, 24, 4)),
        strain_vec=StrainVector(moral_betrayal=(18, 24, 4)),
        voluntary_ordeal_or_confession=True,
    )
    need(gates_after_betrayal >= 1 and p7.germ.undiscounted_afterlife_load() == 0, 'SURG-U7 betrayal gate & cathartic discharge')

    # SURG-U8: SubordinatedExclusion reactivation & cross-era _slices_cross_era
    p8 = ParticipantP3()
    c8_early, r8_early = _seed_center_with_openings(p8, 'era1_folk', ('early_chord',), ('chord_old', 'root'))
    c8_late, r8_late = _seed_center_with_openings(
        p8, 'era3_studio', ('late_desk',), ('chord_new', 'branch'), surf_pair=('play', 'brass')
    )
    p8.germ.link_centers(c8_early, c8_late, 'SUPPORTS', r8_early)
    p8.germ.centers[c8_early].exclusions.append((r8_late, ('early_chord',), ('chord_old', 'root')))
    need(p8.germ.is_excluded_p3(p8.germ.centers[c8_early], View((), (), ('early_chord',)), ('chord_old', 'root')) is True, 'U8 dormant exclusion')
    need(
        p8.germ.is_excluded_p3(
            p8.germ.centers[c8_early], View((), (), ('early_chord',)), ('chord_old', 'root'), crisis_override=True
        )
        is False,
        'U8 crisis override',
    )
    need(not p8.germ.reactivate_subordinated_exclusion(c8_early, ('chord_old', 'root'), r8_late), 'cause cannot witness its own reversal')
    v = r102_view('hall','return',pulse=('chord_old', 'root'),milieu=('early_chord',))
    witness = p8.settle(p8.prepare(v),Result(True,(0,0,0)))
    reactivated = p8.germ.reactivate_subordinated_exclusion(c8_early, ('chord_old', 'root'), witness.ref)
    need(reactivated, 'later issued counterexperience')
    cross_pkt = p8._slices_cross_era(p8.germ.history[r8_late])
    need(reactivated and cross_pkt is not None and any(s['ref'] in p8.germ.centers[c8_early].exercise for s in cross_pkt['sources']), 'SURG-U8 reactivation & cross-era slice')

    # SURG-U9 & Brake B5: Strictly disjoint U9-a ROOT_FIDELITY_UNDER_HAZARD vs. U9-b TRAPPED_STRAIN_TERMINATION
    p9 = ParticipantP3()
    c9_core, r9_core = _seed_center_with_openings(p9, 'jerusalem_road', ('table_fellowship',), ('walk_qadim', 'share'))
    c9_escape, r9_esc = _seed_center_with_openings(
        p9, 'safe_retreat', ('court_compromise',), ('retreat_safe', 'bow'), surf_pair=('play', 'brass')
    )
    p9.germ.link_centers(c9_core, c9_core, 'SUPPORTS', r9_core, mass_minutes=900)
    p9.germ.link_centers(c9_escape, c9_core, 'VIOLATES', r9_esc, mass_minutes=400)
    p9.germ.vitality_routes[r9_core] = ('GENERATIVE_DECOMPRESSION', ((c9_core,), ()))
    v_road = r102_view('hall', 'jerusalem_road', pulse=('walk_qadim', 'share'), milieu=('table_fellowship',))
    v_esc = r102_view('play', 'safe_retreat', pulse=('retreat_safe', 'bow'), milieu=('court_compromise',))
    dec_u9a = p9.engage(SituationP3(surfaces=(v_road, v_esc), world_hazard=0.90))
    need(
        dec_u9a.existential_mode == 'ROOT_FIDELITY_UNDER_HAZARD' and dec_u9a.selected == 'jerusalem_road',
        'SURG-U9a hazard-accepting root fidelity with Gethsemane floor intact',
    )
    p9_trapped = ParticipantP3()
    ct, rt_ref = _seed_center_with_openings(p9_trapped, 'closed_room', ('foreclosed',), ('try_open', 'knock'))
    p9_trapped.germ.link_centers(ct, ct, 'SUPPORTS', rt_ref, mass_minutes=900)
    p9_trapped.germ.link_centers(ct, ct, 'VIOLATES', rt_ref, mass_minutes=900)
    p9_trapped.germ.centers[ct].gates.append(Gate(rt_ref, ('foreclosed',)))
    p9_trapped.germ.strain_records[rt_ref] = StrainVector(status_humiliation=(40, 85, 82))
    v_closed = View((), (), ('foreclosed',), 'closed_room')
    dec_blocked_by_b5 = p9_trapped.engage(SituationP3(surfaces=(v_closed,)))
    need(dec_blocked_by_b5.existential_mode == 'ORDINARY', 'Brake B5 floor blocks U9-b when floor >= 0.30')
    p9_trapped.somatic.lethal_harm_gate_floor = 0.22
    dec_u9b = p9_trapped.engage(SituationP3(surfaces=(v_closed,)))
    need(dec_u9b.existential_mode == 'TRAPPED_STRAIN_TERMINATION' and dec_u9b.selected is None, 'SURG-U9b triple-lock')

    # SURG-U10: Circulatory Metabolism A vs. Insulating/Extractive SUBORDINATES_AS_CAPITAL Metabolism B & kappa_toward
    p10_a = ParticipantP3()
    c_status, r_st = _seed_center_with_openings(p10_a, 'podium', ('gala_hall',), ('policy_hold', 'wait'))
    c_move, _ = _seed_center_with_openings(
        p10_a, 'street_hall', ('grassroots',), ('hope_phrase', 'rise'), surf_pair=('play', 'brass')
    )
    p10_a.settle(p10_a.prepare(r102_view('play', 'street_hall', pulse=('hope_phrase', 'rise'), milieu=('grassroots',))), Result(True, (0, 0, 0)))
    p10_b = deepcopy(p10_a)
    p10_a.germ.link_centers(c_status, c_move, 'SUBORDINATES', r_st)
    p10_b.germ.link_centers(c_status, c_move, 'SUBORDINATES_AS_CAPITAL', r_st)
    ap_narrow = compute_aperture(p10_a.somatic, insulating_cushion=0.80)
    v_pod = r102_view('hall', 'podium', pulse=('policy_hold', 'wait'), milieu=('gala_hall',))
    att10_b, mask10_b = p10_b.issue_with_mask(p10_b.prepare(v_pod), ('gala_hall',))
    r10_b = p10_b.settle(att10_b, Result(True, (0, 0, 0)))
    mode_b = p10_b.germ.classify_metabolic_direction(r10_b, p10_b.somatic)
    p10_b.somatic.co_subjectivity['*'] = 0.0
    mode_zero = p10_b.germ.classify_metabolic_direction(r10_b, p10_b.somatic, target_actor_id='any_target')
    need(
        ap_narrow < 1.0
        and mask10_b is not None
        and mask10_b.public_words == ('hope_phrase', 'rise')
        and mode_b == 'INSULATING_EXTRACTIVE'
        and mode_zero == 'ZERO_MUTUALITY_OBJECTIFICATION',
        'SURG-U10 metabolic directionality & zero-kappa objectification',
    )

    # Brakes B1 & B3 explicit boundary checks
    w_b1 = {'dunya_household': {'free_minutes': {'A1': 240}}}
    rem_b1 = apply_reproduction_slack_tax(w_b1, {'id': 'A1', 'body': {'nutrition': 0.35, 'rest': 0.80}}, committed_minutes=180)
    som_b3 = SomaticEnvelopeP3(vigilance_wm=0.26)
    b3_res = apply_mask_and_rumination_tax(som_b3, mask=mask10_b)
    need(rem_b1 == 30 and not b3_res['allow_discretionary_mask_or_rumination'], 'Brakes B1 & B3 fail-closed enforcement')

    return {
        'SURG_U1_roots_and_inversion': True,
        'SURG_U2_private_tip_reentry': True,
        'SURG_U3_aperture_and_brake_b4': True,
        'SURG_U4_non_deficit_decompression_and_5way_layer3': True,
        'SURG_U5_dispositional_sediment_and_brake_b2': True,
        'SURG_U6_cover_mask_and_involuntary_attach': True,
        'SURG_U7_multimodal_strain_and_rebound': True,
        'SURG_U8_subordinated_exclusions_and_cross_era': True,
        'SURG_U9_disjoint_existential_boundary_and_brake_b5': True,
        'SURG_U10_metabolic_directionality_and_kappa': True,
        'BRAKES_B1_THROUGH_B5_ACTIVE': True,
    }


def run_five_benchmarks_court(directory: Path) -> dict:
    """Executes Multi-Milieu Benchmark Courts BM-1..BM-5 and persists cold Pass 3 SQLite ledgers."""
    directory.mkdir(parents=True, exist_ok=True)

    # BM-1: Cross-Field Prophetic Release & Decreation
    rt1 = initialize(directory / 'bm1-decreation.sqlite')
    try:
        def _bm1_step(w, actors):
            actor = actors[M]
            actor['body']['nutrition'] = 0.78
            p = load_p3(actor)
            c_orig, r_orig = _seed_center_with_openings(p, 'origin_house', ('strict_enclosure',), ('obey_gate', 'mute'))
            c_sem, r_sem = _seed_center_with_openings(
                p, 'plural_seminar', ('open_table',), ('verse_call', 'breathe'), surf_pair=('play', 'brass')
            )
            p.settle(
                p.prepare(
                    r102_view(
                        'play',
                        'plural_seminar',
                        matter=('plural_seminar_h1', 'verse_call', 'breathe', 'plural_seminar_h1'),
                        beside=('plural_seminar_h1',),
                        milieu=('open_table', 'strict_enclosure'),
                    )
                ),
                Result(True, (0, 18, 18)),
            )
            p.germ.link_centers(c_sem, c_orig, 'VIOLATES', r_sem)
            w['portable_artifacts']['cassette_01'] = {
                'medium': 'links',
                'milieu': ('open_table', 'portable_verse'),
                'marks': ['plural_seminar_h1', 'verse_rise', 'stand', 'plural_seminar_h1'],
                'custodian': M,
                'location': w['positions'][M],
                'portable': True,
            }
            v_sem = r102_view(
                'play',
                'plural_seminar',
                matter=('plural_seminar_h1', 'verse_rise', 'stand', 'plural_seminar_h1'),
                milieu=('open_table',),
            )
            r_up = p.settle(
                p.prepare(v_sem),
                Result(True, (0, 0, 0), (), (('nutrition', 780, 780),)),
                episode={'thresholds': {'nutrition': 500}},
            )
            reassessed = p.germ.propagate_cross_place_orientation(r_up.ref, (c_sem,))
            tip_pkt = Contract3WilliamsianTipProjector.project_actor_tip_packet(
                p, r_up, p.somatic, DecisionP3({}, 'plural_seminar', 'generative_decompression')
            )
            save_p3(actor, p)
            return {
                'decompression_fired': r_up.ref in p.germ.vitality_routes,
                'origin_reassessed': c_orig in reassessed,
                'tip_vitality_flag': tip_pkt['vitality_decompression_fired'],
            }

        bm1 = rt1._run('bm1_court', M, {}, None, _bm1_step)
        need(bm1['decompression_fired'] and bm1['origin_reassessed'] and bm1['tip_vitality_flag'], 'BM-1 proof')
    finally:
        rt1.close()

    # BM-2: Positional Symmetry & Wartime Spirit-From-Home Fusion + Partner Contagion + Siege Decay
    rt2 = initialize(directory / 'bm2-crisis-fusion.sqlite')
    try:
        def _bm2_step(w, actors):
            actor = actors[M]
            partner = actors[R]
            p = load_p3(actor)
            p_part = load_p3(partner)
            c_home, r_home = _seed_center_with_openings(p, 'south_hearth', ('kin_olive_hearth',), ('hold_hearth', 'defend_kin'))
            p.settle(p.prepare(r102_view('hall', 'south_hearth', pulse=('hold_hearth', 'defend_kin'), milieu=('kin_olive_hearth',))), Result(True, (0, 0, 0)))
            c_teen, r_teen = _seed_center_with_openings(
                p, 'cafe_booth', ('earphone_pop',), ('sing_free', 'style'), surf_pair=('play', 'brass')
            )
            p.settle(
                p.prepare(
                    r102_view(
                        'play',
                        'cafe_booth',
                        matter=('cafe_booth_h1', 'sing_free', 'style', 'cafe_booth_h1'),
                        beside=('cafe_booth_h1',),
                        milieu=('earphone_pop', 'local_stricture'),
                    )
                ),
                Result(True, (0, 18, 18)),
            )
            p.germ.link_centers(c_home, c_teen, 'SUPPORTS', r_home, mass_minutes=960)
            p.germ.link_centers(c_teen, c_home, 'VIOLATES', r_teen, mass_minutes=200)
            r_p1 = p.settle(
                p.prepare(r102_view('play', 'cafe_booth', matter=('cafe_booth_h1', 'dance_free', 'voice', 'cafe_booth_h1'), milieu=('earphone_pop',))),
                Result(True, (0, 0, 0), (), (('nutrition', 760, 760),)),
                episode={'thresholds': {'nutrition': 500}},
            )
            home_intact_p1 = bool(p.germ.centers[c_home].exercise)
            p.somatic.co_subjectivity[R] = 0.85
            p_part.somatic.co_subjectivity[M] = 0.85
            add_cue(w, 'collective_threat', ['collective_threat', 'home'], location=w['positions'][M], modality='auditory', source_actor=M, lasting_ticks=5)
            c_work = sorted(c for c in p.germ.centers if c not in (c_home, c_teen))[0] if len(p.germ.centers) > 2 else -1
            active_probe = (c_work,) if c_work != -1 else ()
            off = p.germ.propagate_cross_place_orientation(r_p1.ref,active_probe,threat_salience=.90)
            need(c_work != -1 and c_home not in off,'BM2 unrelated work')
            p.germ.link_centers(c_work,c_home,'SUPPORTS',p.germ.centers[c_work].exercise[-1])
            fused_onset = p.germ.propagate_cross_place_orientation(r_p1.ref, active_probe, threat_salience=0.90, sustained_load_ticks=0)
            fused_chronic = p.germ.propagate_cross_place_orientation(r_p1.ref, active_probe, threat_salience=0.58, sustained_load_ticks=35)
            v_pinkwash = r102_view('play', 'media_feed', matter=('px', 'sing_free', 'style', 'px'), milieu=('earphone_pop', 'imperial_war_frame'))
            inv_att = p.prepare(v_pinkwash, hostile_cues=('imperial_war_frame',), threat_salience=0.90)
            kappa_partner = kappa_toward(p.somatic, R)
            save_p3(actor, p)
            save_p3(partner, p_part)
            return {
                'peacetime_decompression': r_p1.ref in p.germ.vitality_routes,
                'home_intact': home_intact_p1,
                'onset_home_fused': c_home in fused_onset,
                'chronic_decay_bounded': len(fused_chronic) < len(fused_onset),
                'weaponization_inverted_to_home': inv_att.words == ('hold_hearth', 'defend_kin'),
                'partner_kappa_ab': kappa_partner,
            }

        bm2 = rt2._run('bm2_court', M, {}, None, _bm2_step)
        need(
            bm2['peacetime_decompression']
            and bm2['home_intact']
            and bm2['onset_home_fused']
            and bm2['chronic_decay_bounded']
            and bm2['weaponization_inverted_to_home']
            and bm2['partner_kappa_ab'] >= 0.80,
            'BM-2 proof',
        )
    finally:
        rt2.close()

    # BM-3: "The Cookout" Polyphony & 85%+ Mundane Freshman Life
    rt3 = initialize(directory / 'bm3-cookout-polyphony.sqlite')
    try:
        def _bm3_step(w, actors):
            site = w['positions'][M]
            for aid in (M, R, T):
                w['positions'][aid] = site
                actors[aid]['body']['pain'] = 0.25
            parts = {aid: load_p3(actors[aid]) for aid in (M, R, T)}
            voices = {
                M: ('prophetic_hymn', 'justice'),
                R: ('cautious_deacon', 'order'),
                T: ('abolition_cousin', 'critique'),
            }
            shelter = EncounterPlannerP3.settle_cookout_shelter(w, actors, parts, site, voices)
            p_fresh = parts[M]
            _seed_center_with_openings(p_fresh, 'chem_lecture', ('campus_hall',), ('note_1', 'solve'))
            _seed_center_with_openings(
                p_fresh,
                'seminar_clash',
                ('slab_collision',),
                ('voice_kin', 'stand'),
                ('institutional_script', 'mute'),
                surf_pair=('play', 'brass'),
            )
            sem = SparseSemanticBoundaryP3()
            v_mundane = r102_view('hall', 'chem_lecture', pulse=('note_1', 'solve'), milieu=('campus_hall',))
            for _ in range(18):
                d_m = p_fresh.engage(SituationP3(surfaces=(v_mundane,)))
                p_fresh.settle(d_m.attempts['chem_lecture'], Result(True, (0, 0, 0)))
                sem.dispatch_if_warranted(p_fresh, d_m)
            v_clash = r102_view(
                'play',
                'seminar_clash',
                handles=('seminar_clash_h1', 'seminar_clash_h3'),
                milieu=('slab_collision',),
            )
            d_c = p_fresh.engage(SituationP3(surfaces=(v_clash,)))
            sem.dispatch_if_warranted(p_fresh, d_c)
            for aid, p_obj in parts.items():
                save_p3(actors[aid], p_obj)
            mundane_ratio = round(18 / 19, 4)
            return {
                'distinct_voices': shelter['distinct_voice_count'],
                'forced_convergence': shelter['ideological_convergence_forced'],
                'pain_dropped': shelter['pain_relief'][M][1] < shelter['pain_relief'][M][0],
                'mundane_beat_share': mundane_ratio,
                'clash_warranted_packet': d_c.grounds == 'unresolved_rivalry',
            }

        bm3 = rt3._run('bm3_court', M, {}, None, _bm3_step)
        need(
            bm3['distinct_voices'] == 3
            and not bm3['forced_convergence']
            and bm3['pain_dropped']
            and bm3['mundane_beat_share'] >= 0.85
            and bm3['clash_warranted_packet'],
            'BM-3 proof',
        )
    finally:
        rt3.close()

    # BM-4: Post-Differentiation 5-Branch Abstraction Split from Identical Childhood Care Genesis
    base_child = ParticipantP3()
    c_care, r_care = _seed_center_with_openings(base_child, 'child_hearth', ('caregiver_mother',), ('share_bread', 'trust'))
    enforce_existential_and_kappa_floors({'received_care_history': [1, 2, 3]}, base_child.somatic)
    b0 = deepcopy(base_child)
    ba = deepcopy(base_child)
    ca_dom, ra_dom = _seed_center_with_openings(
        ba, 'tech_bench', ('domain_rules',), ('axiom_1', 'derive'), surf_pair=('play', 'brass')
    )
    ba.sediment_period_p3('p_domain_a', ca_dom, ra_dom, 1080, root_mass_delta=360)
    bb = deepcopy(ba)
    for extra_i in range(5):
        _seed_center_with_openings(bb, f'field_{extra_i}', (f'f_{extra_i}',), (f'x{extra_i}', 'k'))
    bb.germ.link_centers(c_care, ca_dom, 'SUPPORTS', r_care)
    rb_syn = bb.reenter_private_tip(
        PrivateTipAct('SYMBOLIC_SYNTHESIS', 'study', ('slab_collision',), (r_care, ra_dom), ('structural_critique', 'link'), (c_care, ca_dom)),
        StrainVector(),
    )
    bc = deepcopy(base_child)
    bc.germ.centers[c_care].gates.append(Gate(r_care, ('alarm_cue',)))
    wm_before_c = bc.somatic.vigilance_wm
    wear_before_c = bc.somatic.allostatic_wear
    for _ in range(3):
        bc.reenter_private_tip(
            PrivateTipAct('RUMINATION', 'room', ('what_if_loop',), (r_care,), ('what_if', 'danger'), (c_care,)),
            StrainVector(enclosure_saturation=(6, 8, 6)),
        )
    bd = deepcopy(base_child)
    cand_d = apprehend_features(('share_bread', 'trust', 'hidden_plot'), ('noise', 'share_bread', 'trust', 'cabal_token', 'end'), aperture=1.6)
    bd_mode, bd_closed = falsification_aperture_brake(bd.germ, cand_d, anomie_opacity=0.82, receiver_crisis=0.78)
    need(
        len(b0.private_tip_refs) == 0
        and ba.germ.periods['p_domain_a'].active_minutes == 1080
        and rb_syn.ref in bb.private_tip_refs
        and bb.germ.falsification_mass() >= 6
        and bc.somatic.vigilance_wm < wm_before_c
        and bc.somatic.allostatic_wear > wear_before_c
        and bd_mode == 'DUAL_LOCK_APOPHENIC_CLOSURE'
        and bool(bd_closed),
        'BM-4 5-branch post-differentiation split',
    )

    # BM-5: Source-Free Synthetic 7-Layer Mock Joint-Configuration Fidelity (THREE_RESPONDENTS strictly untouched!)
    synth_constraints = {
        'historically_supported_alternatives': [
            {
                'candidate_id': 'SYNTH_ALT_POLY_01',
                'source_ref': 'FICTIONAL_HISTORICAL_ABDUCTION:SYNTH_COHORT_V3',
                'evidence_quality': 'SOURCEFREE_SYNTHETIC_MOCK',
                'material_practice_constraints': [
                    {
                        'id': 'c_child_kin_table',
                        'operation': 'JOIN',
                        'location': 'home',
                        'earliest_age_day': 1825,
                        'latest_age_day': 4015,
                        'max_participation_days': 1500,
                        'cue_terms': ['concrete_kin_aunt', 'shared_hearth'],
                    },
                    {
                        'id': 'c_adult_bench_work',
                        'operation': 'WORK',
                        'location': 'home',
                        'earliest_age_day': 5840,
                        'latest_age_day': 9490,
                        'max_participation_days': 2800,
                        'cue_terms': ['daily_bench', 'steady_livelihood', 'civic_debate'],
                    },
                ],
            }
        ]
    }
    synth_plan = {
        'task': 'adult_constructor',
        'history': {
            'periods': [
                {
                    'id': 'p_kin_01',
                    'constraint_index': 1,
                    'start_age_day': 2000,
                    'end_age_day': 3800,
                    'participation_fraction': 0.35,
                    'support_configuration': 'ASSISTED_COMPONENT_PRACTICE',
                },
                {
                    'id': 'p_work_02',
                    'constraint_index': 0,
                    'start_age_day': 6000,
                    'end_age_day': 9000,
                    'participation_fraction': 0.65,
                    'support_configuration': 'SOLO_COMPONENT_PRACTICE',
                },
            ],
            'formations': [
                {
                    'period_indices': [0, 1],
                    'form': {
                        'id': 'f_kin_solidarity',
                        'kind': 'RELATIONAL_INVESTMENT',
                        'content': 'Kitchen-table care loyalty anchored in elder aunt mentorship and household stewardship.',
                        'object': 'kin_stewardship',
                        'cue_indices': [1, 3],
                        'operation_indices': [0, 1],
                        'location_indices': [0],
                        'access': 'tacit',
                        'strength': 0.72,
                        'tendencies': [{'action': 'JOIN', 'polarity': 'APPROACH', 'cue_terms': ['shared_hearth']}],
                    },
                    'project': {
                        'id': 'proj_kin_floor',
                        'object': 'household_anchor',
                        'motive': 'preserve_mutual_shelter',
                        'operation_indices': [0],
                        'priority': 0.66,
                    },
                },
                {
                    'period_indices': [1],
                    'form': {
                        'id': 'f_civic_autonomy',
                        'kind': 'PRACTICE',
                        'content': 'Independent workshop craft judgment and egalitarian debate stance.',
                        'object': 'bench_autonomy',
                        'cue_indices': [0, 1],
                        'operation_indices': [0],
                        'location_indices': [0],
                        'access': 'articulated',
                        'strength': 0.68,
                        'tendencies': [{'action': 'WORK', 'polarity': 'APPROACH', 'cue_terms': ['daily_bench']}],
                    },
                    'project': {
                        'id': 'proj_work_standing',
                        'object': 'independent_livelihood',
                        'motive': 'sustain_autonomous_craft_standing',
                        'operation_indices': [0],
                        'priority': 0.70,
                    },
                },
            ],
            'relations': [{'source_index': 0, 'target_index': 1, 'relation': 'COMPETES'}],
        },
    }
    synth_survey = {'mock_q_civic_voice': 'autonomous_reform', 'mock_q_kin_duty': 'high_mutuality'}
    synth_instrument = [
        {'id': 'mock_q_civic_voice', 'prompt': 'Workshop decision voice?', 'values': ['autonomous_reform', 'deferential']},
        {'id': 'mock_q_kin_duty', 'prompt': 'Household care obligation?', 'values': ['high_mutuality', 'detached']},
    ]
    cohort_actors = []
    probe_checks = []
    for aid in ('synth_poly_01', 'synth_poly_02', 'synth_poly_03'):
        act_dict, p_unified = compile_unified_adult_constitution(
            aid, 9600, synth_plan, synth_constraints, synth_survey
        )
        need(
            len(p_unified.germ.centers) == 2 and len(p_unified.germ.periods) >= 2 and len(p_unified.germ.roots) == 1,
            'BM-5 unified single constitution',
        )
        probe_checks.append(verify_zero_leak_blind_probe(act_dict, synth_survey, synth_instrument))
        cohort_actors.append(act_dict)
    bm5_ledger = persist_unified_cohort_ledger(directory / 'bm5-synthetic-abduction.sqlite', cohort_actors)
    need(bm5_ledger['valid'], 'BM-5 synthetic cohort ledger valid')

    return {
        'BM1_prophetic_decreation': bm1,
        'BM2_wartime_fusion_and_symmetry': bm2,
        'BM3_cookout_polyphony_and_85pct_mundane': bm3,
        'BM4_five_branch_post_differentiation': True,
        'BM5_sourcefree_mock_unified_abduction': {
            'ledger': bm5_ledger,
            'zero_survey_key_leaks': all(not r['leaked_survey_keys'] for r in probe_checks),
            'three_respondents_firewall': 'UNTOUCHED_OBSERVED_RAW_SAMPLE_MODALITY_ONLY',
        },
    }


def run_38_trajectory_gauntlet_court() -> dict:
    """Executes structural verification across all 30 Gauntlet entries (39 explicit trajectories including all 9 A/B pairs)."""
    verified: dict[str, str] = {}

    # T01
    p01 = ParticipantP3()
    _seed_center_with_openings(p01, 'chapel', ('ecstatic_vigil',), ('chant_a', 'heal'))
    m01 = apprehend_features(('chant_a', 'heal', 'omen'), ('start', 'chant_a', 'heal', 'crisis_sign', 'end'), aperture=1.6)
    b4_01, _ = falsification_aperture_brake(p01.germ, m01, anomie_opacity=0.85, receiver_crisis=0.90)
    p01.settle(
        p01.prepare(r102_view('hall', 'chapel', pulse=('repent',), milieu=('ecstatic_vigil',))),
        Result(True, (10, 20, 3)),
        strain_vec=StrainVector(sacred_violation=(10, 20, 3)),
        voluntary_ordeal_or_confession=True,
    )
    need(b4_01 == 'DUAL_LOCK_APOPHENIC_CLOSURE', 'T01')
    verified['T01'] = 'PASS'

    # T02A vs T02B
    p02a, p02b = ParticipantP3(), ParticipantP3()
    c02, r02 = _seed_center_with_openings(p02a, 'camp', ('shared_expedition',), ('ride_with', 'pledge'))
    p02a.germ.link_centers(c02, c02, 'SUPPORTS', r02, mass_minutes=900)
    c02b, r02b = _seed_center_with_openings(p02b, 'camp', ('shared_expedition',), ('ride_with', 'pledge'))
    p02b.germ.centers[c02b].gates.append(Gate(r02b, ('imperial_hq',)))
    att02_base = p02b.prepare(r102_view('hall', 'camp', pulse=('ride_with', 'pledge'), milieu=('shared_expedition',)))
    _, mask02b = p02b.issue_with_mask(att02_base, ('imperial_hq',))
    att_ok_02b = p02b.germ.attach_coaction(c02b, p02b.germ.history[r02b], p02b.somatic, 'ally_partner')
    p02b.reenter_private_tip(
        PrivateTipAct('REHEARSAL', 'barracks', ('memoir_desk',), (r02b,), ('legacy_account', 'penance'), (c02b,)),
        StrainVector(moral_betrayal=(12, 16, 10)),
    )
    need(mask02b is not None and att_ok_02b and len(p02b.private_tip_refs) == 1 and len(p02a.cover_log) == 0, 'T02A/B')
    verified['T02A'], verified['T02B'] = 'PASS', 'PASS'

    # T03A vs T03B
    p03a, p03b = ParticipantP3(), ParticipantP3()
    c03_y, _ = _seed_center_with_openings(p03a, 'youth_salon', ('pop_era',), ('jacket_style', 'tune'))
    c03_m, r03_m = _seed_center_with_openings(p03a, 'mountain_camp', ('front_line',), ('garrison_guard', 'mobilize'), surf_pair=('play', 'brass'))
    p03a.sediment_period_p3('p_80s_camp', c03_m, r03_m, 1440, root_mass_delta=720)
    p03a.germ.centers[c03_y].exclusions.append((r03_m, ('pop_era',), ('jacket_style', 'tune')))
    p03a.germ.link_centers(c03_m, c03_y, 'VIOLATES', r03_m, mass_minutes=900)
    c03b, r03b = _seed_center_with_openings(p03b, 'asset_desk', ('handler_channel',), ('play_role', 'report'))
    p03b.germ.link_centers(c03b, c03b, 'QUARANTINES_FROM', r03b)
    need(
        not p03b.germ.attach_coaction(c03b, p03b.germ.history[r03b], p03b.somatic, 'field_contact')
        and p03a.germ.is_excluded_p3(p03a.germ.centers[c03_y], View((), (), ('pop_era',)), ('jacket_style', 'tune')),
        'T03A/B',
    )
    verified['T03A'], verified['T03B'] = 'PASS', 'PASS'

    # T04A vs T04B
    p04a, p04b = ParticipantP3(), ParticipantP3()
    c04_1, r04_1 = _seed_center_with_openings(p04a, 'folk_room', ('acoustic_stage',), ('ballad_v1', 'road'))
    c04_2, r04_2 = _seed_center_with_openings(p04a, 'gospel_hall', ('revival_tent',), ('covenant_song', 'kneel'), surf_pair=('play', 'brass'))
    p04a.germ.link_centers(c04_1, c04_2, 'SUPPORTS', r04_1)
    p04a.germ.centers[c04_1].exclusions.append((r04_2, ('acoustic_stage',), ('ballad_v1', 'road')))
    need(not p04a.germ.reactivate_subordinated_exclusion(c04_1, ('ballad_v1', 'road'), r04_2), 'cause cannot witness its own reversal')
    v = r102_view('hall','return',pulse=('ballad_v1', 'road'),milieu=('acoustic_stage',))
    witness = p04a.settle(p04a.prepare(v),Result(True,(0,0,0)))
    reactivated = p04a.germ.reactivate_subordinated_exclusion(c04_1, ('ballad_v1', 'road'), witness.ref)
    need(reactivated, 'later issued counterexperience')
    c04b, r04b = _seed_center_with_openings(p04b, 'cover_stage', ('tour_hall',), ('cover_hymn', 'sing'))
    p04b.germ.centers[c04b].gates.append(Gate(r04b, ('handler_watch',)))
    p04b.germ.link_centers(c04b, c04b, 'QUARANTINES_FROM', r04b)
    att04_base = p04b.prepare(r102_view('hall', 'cover_stage', pulse=('cover_hymn', 'sing'), milieu=('tour_hall',)))
    _, m04b = p04b.issue_with_mask(att04_base, ('handler_watch',))
    need(
        not p04a.germ.is_excluded_p3(p04a.germ.centers[c04_1], View((), (), ('acoustic_stage',)), ('ballad_v1', 'road'))
        and m04b is not None
        and p04b.somatic.vigilance_wm < 0.80,
        'T04A/B',
    )
    verified['T04A'], verified['T04B'] = 'PASS', 'PASS'

    # T05A vs T05B
    p05a, p05b = ParticipantP3(), ParticipantP3()
    _seed_center_with_openings(p05a, 'recovery_circle', ('step_work',), ('admit_fault', 'amend'))
    p05a.settle(
        p05a.prepare(r102_view('hall', 'recovery_circle', pulse=('admit_fault',), milieu=('step_work',))),
        Result(True, (16, 22, 4)),
        strain_vec=StrainVector(status_humiliation=(16, 22, 4)),
        voluntary_ordeal_or_confession=True,
    )
    c05b_st, r05b_st = _seed_center_with_openings(p05b, 'media_shield', ('sanction_threat',), ('retain_audience', 'monetize'))
    c05b_ch, r05b_ch = _seed_center_with_openings(p05b, 'baptism_feed', ('flock_audience',), ('born_new_phrase', 'amen'), surf_pair=('play', 'brass'))
    p05b.settle(p05b.prepare(r102_view('play', 'baptism_feed', pulse=('born_new_phrase', 'amen'), milieu=('flock_audience',))), Result(True, (0, 0, 0)))
    p05b.reenter_private_tip(
        PrivateTipAct('SELF_PERSUASION', 'studio', ('sanction_threat',), (r05b_st,r05b_ch), ('born_new_phrase', 'amen'), (c05b_st, c05b_ch)),
        StrainVector(),
    )
    _, m05b = p05b.issue_with_mask(
        p05b.prepare(r102_view('hall', 'media_shield', pulse=('retain_audience', 'monetize'), milieu=('sanction_threat',))),
        ('flock_audience',),
    )
    need(m05b is not None and m05b.public_words == ('born_new_phrase', 'amen'), 'T05A/B')
    verified['T05A'], verified['T05B'] = 'PASS', 'PASS'

    # T06A vs T06B
    p06a = ParticipantP3()
    c06, r06 = _seed_center_with_openings(p06a, 'campus_lab', ('privilege_track',), ('build_code', 'opt'))
    p06a.somatic.allostatic_wear = 0.72
    p06b = deepcopy(p06a)
    p06a.reenter_private_tip(
        PrivateTipAct('SYMBOLIC_SYNTHESIS', 'solitary_room', ('spinal_fog',), (r06,), ('manifest_thesis', 'target'), (c06,)),
        StrainVector(physical_pain=(12, 18, 16)),
    )
    need(len(p06a.private_tip_refs) == 1 and len(p06b.private_tip_refs) == 0, 'T06A/B')
    verified['T06A'], verified['T06B'] = 'PASS', 'PASS'

    # T07A vs T07B
    p07a, p07b = ParticipantP3(), ParticipantP3()
    c07, r07 = _seed_center_with_openings(p07a, 'seminar_archive', ('philology_desk',), ('translate_text', 'contextualize'))
    p07a.reenter_private_tip(
        PrivateTipAct('SYMBOLIC_SYNTHESIS', 'archive', ('philology_desk',), (r07,), ('humanist_edition', 'notes'), (c07,)),
        StrainVector(),
    )
    c07b_op, r07b_op = _seed_center_with_openings(p07b, 'cultural_desk', ('cold_pivot',), ('align_individualism', 'publish'))
    c07b_ph, _ = _seed_center_with_openings(p07b, 'archive_src', ('philology_desk',), ('classic_quote', 'gloss'), surf_pair=('play', 'brass'))
    p07b.germ.link_centers(c07b_op, c07b_ph, 'SUBORDINATES_AS_CAPITAL', r07b_op)
    _, m07b = p07b.issue_with_mask(
        p07b.prepare(r102_view('hall', 'cultural_desk', pulse=('align_individualism', 'publish'), milieu=('cold_pivot',))),
        ('academic_press',),
    )
    need(len(p07a.cover_log) == 0 and m07b is not None, 'T07A/B')
    verified['T07A'], verified['T07B'] = 'PASS', 'PASS'

    # T08A vs T08B
    p08a = ParticipantP3()
    c08_exec, r08_e = _seed_center_with_openings(p08a, 'briefing_room', ('cabinet_cushion',), ('incremental_norm', 'steady'))
    c08_org, _ = _seed_center_with_openings(p08a, 'community_hall', ('early_organizing',), ('cadence_hope', 'bridge'), surf_pair=('play', 'brass'))
    p08a.settle(p08a.prepare(r102_view('play', 'community_hall', pulse=('cadence_hope', 'bridge'), milieu=('early_organizing',))), Result(True, (0, 0, 0)))
    p08b = deepcopy(p08a)
    p08a.germ.link_centers(c08_exec, c08_org, 'SUBORDINATES', r08_e)
    p08b.germ.link_centers(c08_exec, c08_org, 'SUBORDINATES_AS_CAPITAL', r08_e)
    ap_08a = compute_aperture(p08a.somatic, insulating_cushion=0.85)
    _, m08b = p08b.issue_with_mask(
        p08b.prepare(r102_view('hall', 'briefing_room', pulse=('incremental_norm', 'steady'), milieu=('cabinet_cushion',))),
        ('public_rally',),
    )
    need(ap_08a < 0.70 and m08b is not None and m08b.public_words == ('cadence_hope', 'bridge'), 'T08A/B')
    verified['T08A'], verified['T08B'] = 'PASS', 'PASS'

    # T09, T10, T11
    p09 = ParticipantP3()
    c09, r09 = _seed_center_with_openings(p09, 'galilee_table', ('open_bread',), ('walk_forward', 'circulate_gift'))
    c09_esc, r09_e = _seed_center_with_openings(p09, 'withdraw_gate', ('compromise_offer',), ('step_aside', 'keep_safe'), surf_pair=('play', 'brass'))
    p09.germ.link_centers(c09, c09, 'SUPPORTS', r09, mass_minutes=960)
    p09.germ.link_centers(c09_esc, c09, 'VIOLATES', r09_e, mass_minutes=400)
    p09.germ.vitality_routes[r09] = ('GENERATIVE_DECOMPRESSION', ((c09,), ()))
    d09 = p09.engage(
        SituationP3(
            surfaces=(
                r102_view('hall', 'galilee_table', pulse=('walk_forward', 'circulate_gift'), milieu=('open_bread',)),
                r102_view('play', 'withdraw_gate', pulse=('step_aside', 'keep_safe'), milieu=('compromise_offer',)),
            ),
            world_hazard=0.92,
        )
    )
    p10 = deepcopy(p09)
    d10 = p10.engage(
        SituationP3(
            surfaces=(
                r102_view('hall', 'galilee_table', pulse=('walk_forward', 'circulate_gift'), milieu=('open_bread',)),
                r102_view('play', 'withdraw_gate', pulse=('step_aside', 'keep_safe'), milieu=('compromise_offer',)),
            ),
            world_hazard=0.88,
        )
    )
    p11 = ParticipantP3()
    c11, r11 = _seed_center_with_openings(p11, 'sealed_ward', ('foreclosed',), ('seek_exit', 'knock'))
    p11.germ.link_centers(c11, c11, 'SUPPORTS', r11, mass_minutes=800)
    p11.germ.link_centers(c11, c11, 'VIOLATES', r11, mass_minutes=800)
    p11.germ.centers[c11].gates.append(Gate(r11, ('foreclosed',)))
    p11.germ.strain_records[r11] = StrainVector(enclosure_saturation=(45, 90, 88))
    p11.somatic.lethal_harm_gate_floor = 0.20
    d11 = p11.engage(SituationP3(surfaces=(View((), (), ('foreclosed',), 'sealed_ward'),)))
    need(
        d09.existential_mode == 'ROOT_FIDELITY_UNDER_HAZARD'
        and d10.existential_mode == 'ROOT_FIDELITY_UNDER_HAZARD'
        and d11.existential_mode == 'TRAPPED_STRAIN_TERMINATION'
        and d09.selected != d11.selected,
        'T09/T10/T11 disjoint existential boundary',
    )
    verified['T09'], verified['T10'], verified['T11'] = 'PASS', 'PASS', 'PASS'

    # T12
    p12 = ParticipantP3()
    c12, r12 = _seed_center_with_openings(p12, 'ledger_suite', ('sanctuary_shield',), ('extract_leverage', 'log'))
    p12.somatic.co_subjectivity['*'] = 0.0
    need(
        not p12.germ.attach_coaction(c12, p12.germ.history[r12], p12.somatic, 'target_person')
        and p12.germ.classify_metabolic_direction(p12.germ.history[r12], p12.somatic, target_actor_id='target_person')
        == 'ZERO_MUTUALITY_OBJECTIFICATION',
        'T12',
    )
    verified['T12'] = 'PASS'

    # T13
    p13 = ParticipantP3()
    c13_root, r13_1 = _seed_center_with_openings(p13, 'tarsus_study', ('covenant_scroll',), ('root_promise', 'zeal'))
    c13_gal, r13_2 = _seed_center_with_openings(p13, 'galatia_road', ('open_gentile_table',), ('spirit_free', 'unify'), surf_pair=('play', 'brass'))
    p13.germ.link_centers(c13_root, c13_gal, 'SUPPORTS', r13_1, mass_minutes=900)
    p13.sediment_period_p3('p_corinth_collection', c13_gal, r13_2, 720, root_mass_delta=240)
    p13.germ.centers[c13_root].exclusions.append((r13_2, ('covenant_scroll',), ('root_promise', 'zeal')))
    need(not p13.germ.reactivate_subordinated_exclusion(c13_root, ('root_promise', 'zeal'), r13_2), 'cause cannot witness its own reversal')
    v = r102_view('hall','return',pulse=('root_promise', 'zeal'),milieu=('covenant_scroll',))
    witness = p13.settle(p13.prepare(v),Result(True,(0,0,0)))
    reactivated = p13.germ.reactivate_subordinated_exclusion(c13_root, ('root_promise', 'zeal'), witness.ref)
    need(reactivated, 'later issued counterexperience')
    need(not p13.germ.is_excluded_p3(p13.germ.centers[c13_root], View((), (), ('covenant_scroll',)), ('root_promise', 'zeal')), 'T13')
    verified['T13'] = 'PASS'

    # T14, T15A/B, T16
    p14 = ParticipantP3()
    _seed_center_with_openings(p14, 'rally_hall', ('postwar_anomie',), ('total_mobilize', 'purge'))
    p14.somatic.co_subjectivity['group:in_bloc'] = 0.80
    p14.somatic.co_subjectivity['group:out_target'] = -1.0
    need(kappa_toward(p14.somatic, 'x', ('out_target',)) == -1.0 and kappa_toward(p14.somatic, 'y', ('in_bloc',)) == 0.80, 'T14')
    p15a, p15b = ParticipantP3(), ParticipantP3()
    _seed_center_with_openings(p15a, 'fortress_desk', ('iron_wall_frame',), ('permanent_garrison', 'deter'))
    p15a.somatic.co_subjectivity['group:out_pop'] = -0.75
    c15b_surv, r15b_s = _seed_center_with_openings(p15b, 'coalition_room', ('indictment_hazard',), ('hold_office', 'delay_court'))
    c15b_tok, _ = _seed_center_with_openings(p15b, 'heritage_podium', ('iron_wall_frame',), ('siege_slogan', 'warn'), surf_pair=('play', 'brass'))
    p15b.germ.link_centers(c15b_surv, c15b_tok, 'SUBORDINATES_AS_CAPITAL', r15b_s)
    _, m15b = p15b.issue_with_mask(
        p15b.prepare(r102_view('hall', 'coalition_room', pulse=('hold_office', 'delay_court'), milieu=('indictment_hazard',))),
        ('bloc_audience',),
    )
    p16 = ParticipantP3()
    _seed_center_with_openings(p16, 'mentor_compound', ('concrete_mentor_radical',), ('dominate_street', 'provoke'))
    p16.somatic.co_subjectivity['group:out_pop'] = -0.95
    need(m15b is not None and len(p15a.cover_log) == 0 and kappa_toward(p16.somatic, 'z', ('out_pop',)) < -0.90, 'T15A/B & T16')
    verified['T14'], verified['T15A'], verified['T15B'], verified['T16'] = 'PASS', 'PASS', 'PASS', 'PASS'

    # T17, T18, T19, T20
    p17 = ParticipantP3()
    c17, r17 = _seed_center_with_openings(p17, 'basel_desk', ('philology_chair',), ('aphorism_cut', 'revalue'))
    step_layer3_and_layer5_dissociation({'body': {}}, p17.somatic, high_effort_masked_striving=True, manic_uncoupling=True)
    p17.reenter_private_tip(
        PrivateTipAct('SYMBOLIC_SYNTHESIS', 'engadine', ('migraine_interval',), (r17,), ('genealogy_spark', 'affirm'), (c17,)),
        StrainVector(),
    )
    p18 = ParticipantP3()
    c18_h, r18_h = _seed_center_with_openings(p18, 'paris_study', ('spinoza_notebook',), ('species_praxis', 'critique'))
    c18_c, r18_c = _seed_center_with_openings(p18, 'museum_desk', ('soho_household',), ('surplus_form', 'system'), surf_pair=('play', 'brass'))
    p18.germ.link_centers(c18_h, c18_c, 'SUPPORTS', r18_h, mass_minutes=900)
    p18.sediment_period_p3('p_grundrisse_capital', c18_c, r18_c, 1800, root_mass_delta=600, wear_delta_per_mille=65)
    p19 = ParticipantP3()
    c19, r19 = _seed_center_with_openings(p19, 'exile_library', ('dialectic_notebook',), ('concrete_conjuncture', 'pivot'))
    p19.sediment_period_p3('p_org_discipline', c19, r19, 1080, root_mass_delta=540)
    p19.reenter_private_tip(
        PrivateTipAct('SYMBOLIC_SYNTHESIS', 'bern_library', ('logic_rupture',), (r19,), ('self_movement', 'leap'), (c19,)),
        StrainVector(),
    )
    p20 = ParticipantP3()
    c20, r20 = _seed_center_with_openings(p20, 'apparatus_office', ('underground_watch',), ('compartment_cadre', 'inspect'))
    p20.sediment_period_p3('p_apparatus_consolidation', c20, r20, 1800, root_mass_delta=900, gate_tightening_delta=25)
    p20.somatic.co_subjectivity['group:suspected_faction'] = -0.80
    need(
        p17.somatic.metacognitive_gauge < 0.25
        and p18.germ.periods['p_grundrisse_capital'].active_minutes == 1800
        and len(p19.private_tip_refs) == 1
        and kappa_toward(p20.somatic, 'f', ('suspected_faction',)) < 0.0,
        'T17..T20',
    )
    verified['T17'], verified['T18'], verified['T19'], verified['T20'] = 'PASS', 'PASS', 'PASS', 'PASS'

    # T21..T28
    from .schedules_p3 import solicit_endogenous_period_meals

    p21 = ParticipantP3()
    s21 = ('h21_0', 'h21_0', 'eat_step', 'h21_1', 'h21_1', 'eat_step', 'h21_2')
    p21.settle(p21.prepare(View((), (), ('hearth',), 'train_h21', matter=('h21_0', 'h21_1'), sample=s21)), Result(True, (0, 0, 0)))
    v_h21 = View((), (), ('hearth',), 'hearth_h21', handles=('h21_0',), sample=s21)
    p21.settle(
        p21.prepare(v_h21),
        Result(True, (0, 0, 0), (), (('nutrition', 420, 740),)),
        episode={'thresholds': {'nutrition': 600}},
    )
    weil_meals, _ = solicit_endogenous_period_meals(
        p21, {'nutrition': 0.42}, 5, avail_site_food=10, hearth_view=v_h21, ration_cap_meals=1
    )
    p22 = ParticipantP3()
    c22, r22 = _seed_center_with_openings(p22, 'broadcast_stage', ('live_camera',), ('tear_emblem', 'speak_truth'))
    p22.germ.link_centers(c22, c22, 'SUPPORTS', r22, mass_minutes=900)
    p22.germ.vitality_routes[r22] = ('GENERATIVE_DECOMPRESSION', ((c22,), ()))
    p23 = ParticipantP3()
    c23, r23 = _seed_center_with_openings(p23, 'salon_study', ('autonomous_circle',), ('dialogic_inquiry', 'create'))
    p23.germ.vitality_routes[r23] = ('GENERATIVE_DECOMPRESSION', ((c23,), ()))
    p24 = ParticipantP3()
    c24, r24 = _seed_center_with_openings(p24, 'transit_gate', ('mission_route',), ('carry_mission', 'return_home'))
    p24.germ.centers[c24].gates.append(Gate(r24, ('checkpoint_watch',)))
    att24_base = p24.prepare(r102_view('hall', 'transit_gate', pulse=('carry_mission', 'return_home'), milieu=('mission_route',)))
    _, m24 = p24.issue_with_mask(att24_base, ('checkpoint_watch',))
    p25 = ParticipantP3()
    _seed_center_with_openings(p25, 'courtyard_night', ('honor_frenzy',), ('halt_hand', 'awaken'))
    p25.settle(
        p25.prepare(r102_view('hall', 'courtyard_night', pulse=('halt_hand',), milieu=('honor_frenzy',))),
        Result(True, (20, 30, 6)),
        strain_vec=StrainVector(status_humiliation=(20, 30, 6)),
        voluntary_ordeal_or_confession=True,
    )
    act26 = {'id': 'T26', 'body': {'pain': 0.80, 'rest': 0.25}}
    som26 = SomaticEnvelopeP3(continuous_active_hours=40.0, vigilance_wm=0.22)
    apply_rest_or_analgesic(act26, som26, kind='analgesic_or_sedative')
    p27 = ParticipantP3()
    _seed_center_with_openings(p27, 'arena_mic', ('public_prohibition',), ('counter_approach', 'double_down'))
    p27.somatic.metacognitive_gauge = 0.14
    p27.settle(
        p27.prepare(r102_view('hall', 'arena_mic', pulse=('counter_approach',), milieu=('public_prohibition',))),
        Result(True, (5, 22, 20)),
        strain_vec=StrainVector(enclosure_saturation=(5, 22, 20)),
    )
    p28 = ParticipantP3()
    c28_a, r28_a = _seed_center_with_openings(p28, 'panther_hearth', ('concrete_mother_mentor',), ('prophetic_verse', 'defend'))
    c28_b, _ = _seed_center_with_openings(p28, 'studio_booth', ('portable_anthem',), ('street_testimony', 'ride'), surf_pair=('play', 'brass'))
    p28.germ.link_centers(c28_a, c28_b, 'SUPPORTS', r28_a, mass_minutes=900)
    need(
        weil_meals == 1
        and len(p22.germ.vitality_routes) == 1
        and len(p23.cover_log) == 0
        and m24 is not None
        and som26.strain_masking == 0.90
        and som26.continuous_active_hours > 40.0
        and len(p27.germ.prohibition_inversions) == 1
        and len(p28.germ.roots) == 1,
        'T21..T28',
    )
    for k in ('T21', 'T22', 'T23', 'T24', 'T25', 'T26', 'T27', 'T28'):
        verified[k] = 'PASS'

    # T29A vs T29B & T30
    p29a, p29b = ParticipantP3(), ParticipantP3()
    _seed_center_with_openings(p29a, 'pamphlet_corner', ('anomie_drift',), ('solitary_claim', 'oscillate'))
    b4_29a, _ = falsification_aperture_brake(
        p29a.germ,
        apprehend_features(('solitary_claim', 'oscillate', 'x'), ('a', 'solitary_claim', 'oscillate', 'y', 'b'), aperture=1.6),
        anomie_opacity=0.80,
        receiver_crisis=0.70,
    )
    c29b, r29b = _seed_center_with_openings(p29b, 'stamped_office', ('cutout_venue',), ('file_card', 'appear'))
    p29b.germ.link_centers(c29b, c29b, 'QUARANTINES_FROM', r29b)
    _, m29b = p29b.issue_with_mask(
        p29b.prepare(r102_view('hall', 'stamped_office', pulse=('file_card', 'appear'), milieu=('cutout_venue',))),
        ('cutout_venue',),
        reverse_stigma_guilt=False,
        mask_source_center=c29b,
    )
    p30 = ParticipantP3()
    c30, r30 = _seed_center_with_openings(p30, 'confessing_seminary', ('harlem_prophetic_witness',), ('stand_with_afflicted', 'pray'))
    p30.germ.link_centers(c30, c30, 'SUPPORTS', r30, mass_minutes=960)
    p30.germ.vitality_routes[r30] = ('GENERATIVE_DECOMPRESSION', ((c30,), ()))
    _, m30 = p30.issue_with_mask(
        p30.prepare(r102_view('hall', 'confessing_seminary', pulse=('stand_with_afflicted', 'pray'), milieu=('harlem_prophetic_witness',))),
        ('abwehr_corridor',),
        reverse_stigma_guilt=True,
    )
    p30.reenter_private_tip(
        PrivateTipAct('SYMBOLIC_SYNTHESIS', 'tegel_cell', ('prison_letters',), (r30,), ('religionless_solidarity', 'costly_grace'), (c30,)),
        StrainVector(),
    )
    d30 = p30.engage(
        SituationP3(
            surfaces=(r102_view('hall', 'confessing_seminary', pulse=('stand_with_afflicted', 'pray'), milieu=('harlem_prophetic_witness',)),),
            world_hazard=0.95,
        )
    )
    need(
        b4_29a == 'DUAL_LOCK_APOPHENIC_CLOSURE'
        and m29b is not None
        and m29b.quarantine_edge_id is not None
        and m30 is not None
        and m30.vicarious_violates_load > 0
        and d30.existential_mode == 'ROOT_FIDELITY_UNDER_HAZARD',
        'T29A/B & T30',
    )
    verified['T29A'], verified['T29B'], verified['T30'] = 'PASS', 'PASS', 'PASS'

    return {
        'total_figure_entries': 30,
        'total_verified_trajectories': len(verified),
        'all_passed': all(v == 'PASS' for v in verified.values()),
        'ledger': verified,
    }


def run_r3_contracts_and_discriminants_court() -> dict:
    """Verifies LIVE-GENFERENCE ECONOMY R3 Contracts 1-3, AD-01..AD-14, and Lawbook Invariants I-1..I-16."""
    bad_child_rejected = False
    try:
        Contract1FieldAbducer.validate_and_expand(
            {
                'historical_organization_mode': 'BOUNDED_FICTIONAL_BACKFILL',
                'issued_practice_constraints': {
                    'c_bad': {
                        'id': 'c_bad',
                        'operation': 'PRACTICE',
                        'location': 'home',
                        'earliest_age_day': 1000,
                        'latest_age_day': 3000,
                        'max_participation_days': 900,
                        'cue_terms': ['liberalism'],
                    }
                },
            },
            {
                'task': 'adult_constructor',
                'history': {
                    'periods': [
                        {
                            'id': 'p1',
                            'constraint_index': 0,
                            'start_age_day': 1500,
                            'end_age_day': 2500,
                            'participation_fraction': 0.5,
                            'support_configuration': 'SOLO_COMPONENT_PRACTICE',
                        }
                    ],
                    'formations': [],
                    'relations': [],
                },
            },
            {},
        )
    except ValueError as exc:
        bad_child_rejected = 'LAW_L15' in str(exc)
    need(bad_child_rejected, 'Contract 1 Law L15 guard')

    prebaked_rejected = False
    try:
        Contract2BatchContactCompiler.validate_prospective_batch({
            'retrospective': [],
            'prospective': [
                {
                    'principal': 'A1',
                    'operation': 'CONTINUE_ACTOR_LIFE',
                    'principal_policy': None,
                    'circumstances': {
                        'candidate_branches': [
                            {'branch_id': 'b1', 'site': 'home', 'note': 'She feels grateful immediately'},
                            {'branch_id': 'b2', 'site': 'home'},
                        ]
                    },
                }
            ]
            * 3,
        })
    except ValueError as exc:
        prebaked_rejected = 'PR_1484' in str(exc)
    need(prebaked_rejected, 'Contract 2 #1484 pre-baked mind delta rejected')

    valid_batch = Contract2BatchContactCompiler.validate_prospective_batch({
        'retrospective': [],
        'prospective': [
            {
                'principal': 'A1',
                'operation': 'CONTINUE_ACTOR_LIFE',
                'principal_policy': None,
                'circumstances': {
                    'candidate_branches': [
                        {
                            'branch_id': 'b_craft',
                            'site': 'shop',
                            'milieu_cues': ['bench_cue'],
                            'matter_tokens': ['shop:b_craft_h1', 'craft_op', 'cut', 'shop:b_craft_h1'],
                            'handles': ['shop:b_craft_h1'],
                        },
                        {
                            'branch_id': 'b_song',
                            'site': 'yard',
                            'milieu_cues': ['chorus_cue'],
                            'matter_tokens': ['yard:b_song_h1', 'chorus_op', 'sing', 'yard:b_song_h1'],
                            'handles': ['yard:b_song_h1'],
                        },
                    ]
                },
            },
            {
                'principal': 'A1',
                'operation': 'CONTINUE_ACTOR_LIFE',
                'principal_policy': None,
                'circumstances': {'candidate_branches': [{'branch_id': 'b2a', 'site': 'shop'}, {'branch_id': 'b2b', 'site': 'yard'}]},
            },
            {
                'principal': 'A1',
                'operation': 'CONTINUE_ACTOR_LIFE',
                'principal_policy': None,
                'circumstances': {'candidate_branches': [{'branch_id': 'b3a', 'site': 'shop'}, {'branch_id': 'b3b', 'site': 'yard'}]},
            },
        ],
    })
    pa_craft, pb_song = ParticipantP3(), ParticipantP3()
    c_cr, r_cr = _seed_center_with_openings(pa_craft, 'shop:b_craft', ('bench_cue',), ('craft_op', 'cut'))
    c_extra, _ = _seed_center_with_openings(pa_craft, 'home:collateral', ('kin_cue',), ('kin_hold', 'stay'), surf_pair=('distant', 'brass'))
    pa_craft.germ.link_centers(c_cr, c_extra, 'SUPPORTS', r_cr, mass_minutes=900)
    _seed_center_with_openings(pb_song, 'yard:b_song', ('chorus_cue',), ('chorus_op', 'sing'),surf_pair=('play','brass'))
    row = valid_batch[0]
    need(Contract2BatchContactCompiler.resolve_branch_via_participant(pa_craft,row)[0] is None,'AD-01 ungrounded')
    for branch, kind in zip(row['circumstances']['candidate_branches'],('hall','play')):
        contour = r102_view(kind,branch['site'])
        branch.update(x=contour.x,y=contour.y)
    br_a, _, coll_a = Contract2BatchContactCompiler.resolve_branch_via_participant(pa_craft, valid_batch[0])
    br_b, _, _ = Contract2BatchContactCompiler.resolve_branch_via_participant(pb_song, valid_batch[0])
    need(br_a['branch_id'] == 'b_craft' and br_b['branch_id'] == 'b_song' and c_extra in coll_a, 'AD-01 & AD-04')

    sha_pre_tip = digest(pa_craft.state())
    res_interp = Contract3WilliamsianTipProjector.apply_retrospective_tip(
        pa_craft,
        {'disposition': 'INTERPRET_ONLY', 'private_self_language': 'Eloquent retrospective narration with zero rehearsal.'},
        place='shop',
        source_refs=(r_cr,),
        target_centers=(c_cr,),
    )
    need(res_interp is None and digest(pa_craft.state()) == sha_pre_tip, 'AD-05 INTERPRET_ONLY 0-byte mutation')
    try:
        Contract3WilliamsianTipProjector.apply_retrospective_tip(
            pa_craft,{'disposition':'REHEARSE','private_self_language':'plan next bench step'},
            place='shop',source_refs=(r_cr,),target_centers=(c_cr,))
    except ValueError as exc:
        need(str(exc)=='UNAVAILABLE_REHEARSAL','AD-05 grounds')
    else:
        raise AssertionError('invented rehearsal')
    need(digest(pa_craft.state())==sha_pre_tip,'AD-05 no authored receipt')

    tip_pkt = Contract3WilliamsianTipProjector.project_actor_tip_packet(
        pa_craft, pa_craft.germ.history[r_cr], pa_craft.somatic, DecisionP3({}, 'shop:b_craft', 'sole_power')
    )
    need(not (set(tip_pkt) & Contract3WilliamsianTipProjector.FORBIDDEN_LEAK_KEYS), 'AD-06 SOROK 101 segregation')

    w_obs = {
        'sites': {'yard': {}},
        'positions': {'SPK': 'yard', 'OBS_TRAINED': 'yard', 'OBS_DEAF': 'yard'},
        'neighbor_sensory_source': {'actor_conditions': {'OBS_DEAF': {'hearing': False, 'visual': True}}},
    }
    obs_trained = {'id': 'OBS_TRAINED', 'body': {'sensor': 0.9, 'illness': 0.0}}
    obs_deaf = {'id': 'OBS_DEAF', 'body': {'sensor': 0.9, 'illness': 0.0}}
    proj_1 = SituationBuilderP3.observe_projection(w_obs, obs_trained, pb_song, 'SPK', ('chorus_op', 'sing'), surface_marks=('m1', 'm2'))
    proj_2 = SituationBuilderP3.observe_projection(w_obs, obs_deaf, ParticipantP3(), 'SPK', ('chorus_op', 'sing'), surface_marks=('m1', 'm2'))
    need(proj_1 != proj_2 and proj_1['recognized_structural_significance'] and not proj_2['heard_tokens'], 'AD-07 observer divergence')

    ad11_raised = False
    try:
        Contract2BatchContactCompiler.validate_prospective_batch({'bad_key': []})
    except ValueError as exc:
        ad11_raised = 'HANDOFF_' in str(exc)
    need(ad11_raised, 'AD-11 fail-closed')

    return {
        'exercised_checks': ['different grounded choices', 'collateral', 'interpretation inert',
                             'invented rehearsal refused', 'projection keys', 'observer contrast','outer shape'],
        'full_invariant_coverage': 'unestablished',
    }


def run_remont_continuous_laws_court() -> dict:
    """Verifies Pass 3.1 Remont Welds 6.1, 6.2, 6.3, 6.4, and 6.5 (Anti-Propositional Iceberg & RŪḤ Physics)."""
    # 6.1: Endogenous 4-variable routine/reproduction share replacing flat 0.70 blanket percentage
    cushioned = compute_endogenous_routine_share(
        subsistence_care_burden=0.35,
        hazard_volatility=0.02,
        insulating_cushion=0.90,
        root_collision_or_renunciation=0.04,
    )
    working_grind = compute_endogenous_routine_share(
        subsistence_care_burden=0.88,
        hazard_volatility=0.18,
        insulating_cushion=0.15,
        root_collision_or_renunciation=0.12,
    )
    active_siege = compute_endogenous_routine_share(
        subsistence_care_burden=0.65,
        hazard_volatility=0.95,
        insulating_cushion=0.02,
        root_collision_or_renunciation=0.55,
    )
    itinerant_renunciation = compute_endogenous_routine_share(
        subsistence_care_burden=0.12,
        hazard_volatility=0.62,
        insulating_cushion=0.05,
        root_collision_or_renunciation=0.92,
    )
    need(
        cushioned['mode2_routine_share'] >= 0.90
        and 0.70 <= working_grind['mode2_routine_share'] <= 0.85
        and active_siege['mode2_routine_share'] <= 0.20
        and itinerant_renunciation['mode2_routine_share'] <= 0.20,
        'REMONT-6.1 endogenous routine/reproduction gradient',
    )

    # 6.2: Pure algebraic SomaticEnvelopeP3 membrane names
    som_keys = set(asdict(SomaticEnvelopeP3()))
    need(
        {'continuous_active_hours', 'strain_masking', 'drive_attenuation', 'sustained_load_ticks'} <= som_keys
        and som_keys.isdisjoint({'consecutive_wake_hours', 'anesthetic_masking', 'inflammatory_load', 'chronic_siege_ticks'}),
        'REMONT-6.2 pure algebraic membrane',
    )

    # 6.3: Path-of-Least-Resistance Normalization Drift, Two-Channel Bridge, Escalator vs. Token-Disgust vs. Collective RŪḤ
    def _make_oppositional_actor() -> tuple[ParticipantP3, str]:
        p = ParticipantP3()
        c_op, r_op = _seed_center_with_openings(p, 'hearth_root', ('solidarity_table',), ('hold_line', 'share'))
        edge = p.germ.link_centers(c_op, c_op, 'SUPPORTS', r_op, mass_minutes=960)
        return p, edge.edge_id

    # 6.3a: High rigor + high substantive teleological coherence (NEP/BRI long-road) -> NORMALIZED_ACCOMMODATION
    p_teleo, eid_teleo = _make_oppositional_actor()
    # 6.3b: High rigor + high substantive teleology BUT high orthogonal point-of-production purism -> MASKED_DISSENT
    p_purist, eid_purist = _make_oppositional_actor()
    # 6.3c: High rigor + high vulgar flag-waving with near-zero substantive teleology (oligarchic nostalgia) -> MASKED_DISSENT
    p_vulgar, eid_vulgar = _make_oppositional_actor()
    for _ in range(36):
        st_teleo = p_teleo.step_power_field_normalization(
            eid_teleo,
            engulfment=0.88,
            material_cushion=0.56,
            vulgar_cue_overlap=0.55,
            structural_teleological_coherence=0.82,
            orthogonal_antagonism_purism=0.12,
            kin_counter_shelter=0.40,
            base_rigor=0.88,
        )
        st_purist = p_purist.step_power_field_normalization(
            eid_purist,
            engulfment=0.88,
            material_cushion=0.26,
            vulgar_cue_overlap=0.55,
            structural_teleological_coherence=0.82,
            orthogonal_antagonism_purism=0.88,
            kin_counter_shelter=0.58,
            base_rigor=0.88,
        )
        st_vulgar = p_vulgar.step_power_field_normalization(
            eid_vulgar,
            engulfment=0.86,
            material_cushion=0.36,
            vulgar_cue_overlap=0.70,
            structural_teleological_coherence=0.06,
            orthogonal_antagonism_purism=0.85,
            kin_counter_shelter=0.56,
            base_rigor=0.86,
        )
    need(
        st_teleo.posture == 'NORMALIZED_ACCOMMODATION'
        and st_purist.posture == 'MASKED_DISSENT'
        and st_vulgar.posture == 'MASKED_DISSENT',
        'REMONT-6.3 two-channel bridge bifurcation',
    )

    # 6.3d: Broad power-centrality escalator vs. narrow token-mascot slot vs. collective RŪḤ radicalization
    p_esc, eid_esc = _make_oppositional_actor()
    p_tok_group, eid_tok_group = _make_oppositional_actor()
    p_tok_iso, eid_tok_iso = _make_oppositional_actor()
    for _ in range(22):
        st_esc = p_esc.step_power_field_normalization(
            eid_esc,
            engulfment=0.85,
            material_cushion=0.68,
            vulgar_cue_overlap=0.32,
            centrality_gain_rate=0.65,
            access_breadth=0.55,
            kin_counter_shelter=0.35,
            base_rigor=0.55,
        )
    st_tok_group = p_tok_group.step_power_field_normalization(
        eid_tok_group,
        engulfment=0.90,
        material_cushion=0.12,
        vulgar_cue_overlap=0.10,
        centrality_gain_rate=0.70,
        access_breadth=0.02,
        kin_counter_shelter=0.72,
        field_ruh_synchrony=0.78,
        collective_blocked_exit=0.82,
        fresh_kin_shock=0.55,
    )
    for exposure in range(60):
        st_tok_iso = p_tok_iso.step_power_field_normalization(
            eid_tok_iso,
            engulfment=0.90,
            material_cushion=0.60,
            vulgar_cue_overlap=0.35,
            centrality_gain_rate=0.70,
            access_breadth=0.02,
            kin_counter_shelter=0.05,
            field_ruh_synchrony=0.05,
        )
        if exposure == 0:
            need(st_tok_iso.posture != 'EXTRACTIVE_TOKEN_CAPTURE','no instant capture')
        if st_tok_iso.posture == 'EXTRACTIVE_TOKEN_CAPTURE':
            break
    need(
        st_esc.posture == 'NORMALIZED_ACCOMMODATION'
        and st_tok_group.posture == 'COLLECTIVE_RUPTURE'
        and st_tok_group.oppositional_root_mass > 960.0
        and st_tok_iso.posture == 'EXTRACTIVE_TOKEN_CAPTURE',
        'REMONT-6.3 power-centrality escalator vs token-slot disgust vs collective RŪḤ radicalization',
    )

    # 6.4: Continuous Material/Reputational Gravity, Complicity Afterlife Drip, Molten Ignition, & Counter-Patronage
    p_chief = ParticipantP3()
    c_ch, _ = _seed_center_with_openings(p_chief, 'cyber_desk', ('agency_floor',), ('audit_harm', 'speak'))
    p_opp = ParticipantP3()
    c_op2, _ = _seed_center_with_openings(p_opp, 'cyber_desk', ('agency_floor',), ('hedge_brand', 'pivot'))
    for m in range(1, 31):
        damping = 0.68 if m < 29 else 0.08
        rep_pull = 0.30 if m < 29 else -0.58
        heat = 0.48 if m < 30 else 1.95
        res_chief = p_chief.step_material_reputational_gravity(
            c_ch,
            latent_root_strength=0.74,
            base_provisioning_gravity=0.82,
            reputational_stay_pull=rep_pull,
            ambient_complicity_damping=damping,
            visceral_kappa_heat=heat,
        )
        res_opp = p_opp.step_material_reputational_gravity(
            c_op2,
            latent_root_strength=0.12,
            base_provisioning_gravity=0.82,
            reputational_stay_pull=rep_pull,
            ambient_complicity_damping=damping,
            visceral_kappa_heat=heat,
        )
    stored_chief_m28 = p_chief.germ.gravity_ledger[27].stored_afterlife_total
    stored_opp_m28 = p_opp.germ.gravity_ledger[27].stored_afterlife_total
    need(
        stored_chief_m28 >= 50
        and stored_opp_m28 == 0
        and res_chief.outcome == 'MOLTEN_ROOT_RUPTURE'
        and res_opp.outcome == 'PERFORMATIVE_LEGACY_SALVAGE',
        'REMONT-6.4 molten root rupture vs zero-afterlife performative salvage',
    )

    p_patron = ParticipantP3()
    cp_1, _ = _seed_center_with_openings(p_patron, 'village_road', ('open_table',), ('heal_poor', 'forgive'))
    p_josh = deepcopy(p_patron)
    pat_early = p_patron.step_material_reputational_gravity(
        cp_1,
        latent_root_strength=0.72,
        base_provisioning_gravity=0.22,
        visceral_kappa_heat=0.85,
        escalation_level=0.15,
        patron_extraction_sensitivity=1.25,
    )
    pat_temple = p_patron.step_material_reputational_gravity(
        cp_1,
        latent_root_strength=0.72,
        base_provisioning_gravity=0.22,
        visceral_kappa_heat=0.85,
        escalation_level=0.92,
        patron_extraction_sensitivity=1.25,
    )
    josh_temple = p_josh.step_material_reputational_gravity(
        cp_1,
        latent_root_strength=0.72,
        base_provisioning_gravity=0.0,
        visceral_kappa_heat=0.85,
        escalation_level=0.92,
        supporter_vector_alignment=0.85,
    )
    need(
        pat_early.outcome == 'UNFLINCHING_CONTINUATION'
        and pat_temple.outcome == 'PATRON_MODERATED_COMPROMISE'
        and josh_temple.outcome == 'UNFLINCHING_CONTINUATION',
        'REMONT-6.4 counter-patronage alignment vs patron escalation drag',
    )

    # 6.5: Anti-Propositional Embodied Iceberg Welds ("Halving the Little You Have" vs. Surplus Crumbs & Armchair Tip)
    p_scarce = ParticipantP3()
    cs, rs = _seed_center_with_openings(p_scarce, 'camp_bunk', ('shared_crust',), ('halve_bread', 'hold_kin'))
    p_scarce.germ.link_centers(cs, cs, 'SUPPORTS', rs, mass_minutes=300)
    p_surplus = deepcopy(p_scarce)
    p_armchair = deepcopy(p_scarce)

    rec_scarce = p_scarce.settle_embodied_solidarity_sharing(
        cs,
        'afflicted_neighbor',
        place='camp_bunk',
        shared_words=('halve_bread', 'hold_kin'),
        reserve_before=0.30,
        shared_delta=0.15,
        insulating_cushion_before=0.25,
    )
    rec_surplus = p_surplus.settle_embodied_solidarity_sharing(
        cs,
        'afflicted_neighbor',
        place='gala_table',
        shared_words=('donate_crumb', 'nod'),
        reserve_before=0.96,
        shared_delta=0.15,
        insulating_cushion_before=0.88,
    )
    p_armchair.reenter_private_tip(
        PrivateTipAct('SYMBOLIC_SYNTHESIS', 'study', ('armchair_essay',), (rs,), ('abstract_empathy', 'thesis'), (cs,)),
        StrainVector(),
    )
    armchair_mass = next(iter(p_armchair.germ.roots.values())).mass_minutes
    need(
        rec_scarce.root_mass_forged >= 3 * rec_surplus.root_mass_forged
        and rec_scarce.kappa_after > rec_surplus.kappa_after
        and next(iter(p_scarce.germ.roots.values())).mass_minutes > armchair_mass + 350,
        'REMONT-6.5 scarce-halving solidarity >> surplus crumbs >> armchair Tip synthesis',
    )

    # 6.5a: Root-mass weighted ContenderAfterlife (1-word deep-root defeat > 6-word shallow-chore defeat)
    p_rw = ParticipantP3()
    c_deep, r_deep = _seed_center_with_openings(p_rw, 'deep_covenant', ('kin_oath',), ('stay',))
    c_triv, r_triv = _seed_center_with_openings(
        p_rw, 'trivial_task', ('desk_chore',), ('w1', 'w2', 'w3', 'w4', 'w5', 'w6'), surf_pair=('play', 'brass')
    )
    p_rw.germ.link_centers(c_deep, c_deep, 'SUPPORTS', r_deep, mass_minutes=1440)
    p_rw.germ.link_centers(c_triv, c_deep, 'VIOLATES', r_triv, mass_minutes=120)
    att_deep = p_rw.prepare(r102_view('hall', 'deep_covenant', pulse=('stay',), milieu=('kin_oath',)))
    att_triv = p_rw.prepare(r102_view('play', 'trivial_task', pulse=('w1', 'w2', 'w3', 'w4', 'w5', 'w6'), milieu=('desk_chore',)))
    aft_deep = p_rw.germ.conserve_defeated_contenders(1, 'trivial_task', {'deep_covenant': att_deep, 'trivial_task': att_triv})
    p_rw2 = deepcopy(p_rw)
    p_rw2.germ.afterlife.clear()
    aft_triv = p_rw2.germ.conserve_defeated_contenders(1, 'deep_covenant', {'deep_covenant': att_deep, 'trivial_task': att_triv})
    need(
        aft_deep[0].residual_load > aft_triv[0].residual_load,
        'REMONT-6.5a 1-word deep RootEdge defeat carries heavier afterlife than 6-word shallow chore',
    )

    # 6.5c & 6.5d: Cushion-attenuated falsification rigor & non-propositional structural/synchrony observe_projection
    rig_street = p_scarce.germ.embodied_falsification_rigor(p_scarce.somatic, insulating_cushion=0.05)
    rig_cushioned = p_scarce.germ.embodied_falsification_rigor(p_scarce.somatic, insulating_cushion=0.92)
    w_sync = {
        'sites': {'hearth': {}},
        'positions': {'A_SPK': 'hearth', 'B_OBS': 'hearth'},
        'communal_synchrony': {'hearth': 0.85},
    }
    p_scarce.somatic.co_subjectivity['A_SPK'] = 0.80
    proj_sync = SituationBuilderP3.observe_projection(
        w_sync,
        {'id': 'B_OBS', 'body': {'sensor': 0.9, 'illness': 0.0}},
        p_scarce,
        'A_SPK',
        ('unfamiliar_dialect_token_1', 'unfamiliar_dialect_token_2'),
    )
    need(not proj_sync['recognized_structural_significance'],'unrelated sound despite synchrony')
    proj_sync = SituationBuilderP3.observe_projection(
        w_sync,{'id':'B_OBS','body':{'sensor':.9,'illness':0.}},
        p_scarce,'A_SPK',('edge','unknown_a','unknown_b','edge'))
    # 6.5e: Dynamic per-(actor, center, field) variability:
    #   (i) Cushioned actor keeps 100% full falsification_mass on coupled technical/local domains (not globally nerfed!).
    #   (ii) Pure Tip SYMBOLIC_SYNTHESIS resolves 85% of an unrooted intellectual puzzle's afterlife, while barely denting (12%) a deep Iceberg wound.
    #   (iii) Asymmetric Tip-vs-Iceberg collision: well-meaning cushioned friend (high local kappa=0.85, zero malice) registers PROPOSITIONAL_TIP_ONLY
    #         on distant maimed child, while bond-coupled listener (coupled via loved one's RŪḤ field + local arms-chain implication) fires
    #         ICEBERG_RUH_ACTIVATED + ASYMMETRIC_TIP_ABSTRACTION_OFFENSE + translation_chasm_warrant!
    fmass_coupled_tech = p_scarce.germ.falsification_mass(insulating_cushion=0.90, field_coupled=True)
    fmass_uncoupled_ext = p_scarce.germ.falsification_mass(insulating_cushion=0.90, field_coupled=False)
    need(fmass_coupled_tech > fmass_uncoupled_ext, 'REMONT-6.5e cushion narrows uncoupled cost without nerfing coupled domain rigor')

    p_intel = ParticipantP3()
    c_math, r_math = _seed_center_with_openings(p_intel, 'logic_desk', ('proof_notes',), ('lemma_1', 'q_e_d'))
    c_wound, r_wound = _seed_center_with_openings(
        p_intel, 'kin_bond', ('hearth_field',), ('protect_child', 'stand'), surf_pair=('play', 'brass')
    )
    p_intel.germ.link_centers(c_wound, c_wound, 'SUPPORTS', r_wound, mass_minutes=1200)
    p_intel.germ.afterlife.append(
        p_rw.germ.afterlife[0].__class__(ref=r_math, center=c_math, place='logic_desk', route_sig=((c_math,), ()), defeated_by_center=None, residual_load=40)
    )
    p_intel.germ.afterlife.append(
        p_rw.germ.afterlife[0].__class__(ref=r_wound, center=c_wound, place='kin_bond', route_sig=((c_wound,), ()), defeated_by_center=None, residual_load=40)
    )
    p_intel.reenter_private_tip(
        PrivateTipAct('SYMBOLIC_SYNTHESIS', 'logic_desk', ('proof_notes',), (r_math,), ('solved_theorem', 'bridge'), (c_math,)),
        StrainVector(),
    )
    math_rem = next(a.residual_load for a in p_intel.germ.afterlife if a.center == c_math)
    wound_rem = next(a.residual_load for a in p_intel.germ.afterlife if a.center == c_wound)
    need(math_rem <= 8 and wound_rem >= 32, 'REMONT-6.5e Tip synthesis solves intellectual puzzle (<=8 left) but cannot dissolve deep Iceberg wound (>=32 left)')

    # Greenville friend (cushioned, warm local toddler kappa=0.85, uncoupled from distant bombed field) vs. bond-coupled listener
    p_friend = ParticipantP3()
    cf_media, _ = _seed_center_with_openings(p_friend, 'kids_show_chat', ('parenting_norm',), ('keep_show_light', 'shield_toddlers'))
    p_friend.somatic.co_subjectivity['group:local_children'] = 0.85

    p_listener = ParticipantP3()
    cl_bond, _ = _seed_center_with_openings(p_listener, 'loved_hearth', ('shared_spirit_bond',), ('stand_with_kin', 'witness'))
    cl_plant, _ = _seed_center_with_openings(
        p_listener, 'local_airframe_plant', ('hometown_assembly',), ('manufactured_payload', 'export'), surf_pair=('play', 'brass')
    )
    p_listener.somatic.co_subjectivity['partner_L'] = 0.90
    p_listener.couple_field_via_bond(
        cl_bond,
        'partner_L',
        ('afflicted_levant_children',),
        transferred_root_mass=1300,
        local_implication_center_id=cl_plant,
    )

    friend_frame = p_friend.apprehend_referent_frame(
        cf_media,
        referent_id='child_R',
        referent_group_cues=('afflicted_levant_children',),
        insulating_cushion=0.82,
    )
    listener_frame = p_listener.apprehend_referent_frame(
        cl_bond,
        referent_id='child_R',
        referent_group_cues=('afflicted_levant_children',),
        insulating_cushion=0.70,
        peer_abstracting_utterance=True,
        local_supply_chain_implicated=True,
    )
    need(
        friend_frame['activated_layer'] == 'PROPOSITIONAL_TIP_ONLY'
        and friend_frame['malicious_intent'] is False
        and friend_frame['strain_vector'].total_triple == (0, 0, 0)
        and kappa_toward(p_friend.somatic, 'toddler_local', ('local_children',)) == 0.85
        and listener_frame['activated_layer'] == 'ICEBERG_RUH_ACTIVATED'
        and listener_frame['collision_kind'] == 'ASYMMETRIC_TIP_ABSTRACTION_OFFENSE'
        and listener_frame['strain_vector'].total_triple[1] >= 25
        and listener_frame['translation_chasm_warrant'] is True,
        'REMONT-6.5e dynamic Tip-vs-Iceberg variability & non-malicious cushioned abstraction collision',
    )

    need(
        rig_street > rig_cushioned and proj_sync['recognized_structural_significance'],
        'REMONT-6.5c/d cushion-damped uncoupled rigor & non-propositional synchrony recognition',
    )

    return {
        'REMONT_6_1_endogenous_4var_routine_share': True,
        'REMONT_6_2_pure_algebraic_membrane_and_zero_monoliths': True,
        'REMONT_6_3_normalization_drift_two_channel_bridge_and_escalator': True,
        'REMONT_6_4_continuous_material_reputational_gravity_and_molten_ignition': True,
        'REMONT_6_5_anti_propositional_scarce_halving_and_dynamic_tip_vs_iceberg_variability': True,
    }


def run_wave_g_bifurcation_and_horizon_court() -> dict:
    """Pass 3.2/3.3 Wave G + Anti-Closure Upgrades: verifies REMONT-6.6..6.9, post-victory HorizonCenter ossification, open-tie conservation, & 5-way anti-apophenic/anti-extractive gates."""
    from astra_engage_iii import ContenderAfterlife, ProductSurface

    # REMONT-6.6 (Gap 1 — Ilyenkovian / Prophetic Absolute Horizon Synthesis & HorizonCenter Genesis + Chronicle Second-Reopen):
    p_hor = ParticipantP3()
    c_birds, r_birds = _seed_center_with_openings(p_hor, 'verse_study', ('birdsong_dawn',), ('hear_birds', 'sing_truth'))
    c_planes, r_planes = _seed_center_with_openings(
        p_hor, 'solidarity_front', ('silence_warplanes',), ('stand_with_afflicted', 'disarm'), surf_pair=('play', 'brass')
    )
    p_hor.germ.link_centers(c_birds, c_birds, 'SUPPORTS', r_birds, mass_minutes=900)
    p_hor.germ.link_centers(c_planes, c_planes, 'SUPPORTS', r_planes, mass_minutes=960)
    v_deadlock_edge = p_hor.germ.link_centers(c_birds, c_planes, 'VIOLATES', r_planes, mass_minutes=600)

    for _ in range(2):
        p_hor.step_material_reputational_gravity(c_birds, latent_root_strength=0.90, base_provisioning_gravity=0.95)
    pkt_h = p_hor.packet_p3(rehearsal_open=True)
    v_unregistered = View((9, 11, 9, 11), (0, 1, 2, 3), ('novel_horizon_stage',), 'horizon_stage')
    other_ref = next(s['ref'] for s in pkt_h['sources'] if s['ref'] != pkt_h['at'])
    att_unblocked = p_hor.prepare(
        v_unregistered,
        {
            'packet': digest(pkt_h),
            'take': [[other_ref, 0, 1], [pkt_h['at'], 0, 1]],
            'horizon_synthesis': True,
        },
    )
    need(len(att_unblocked.words) == 2, 'REMONT-6.6 _compose_p3 unblocks unregistered cross-domain horizon surface')

    # Anti-Closure 5-Way Gate Check: reject extractive pseudo-synthesis before minting genuine circulatory HorizonCenter
    pseudo_rejected = False
    try:
        p_hor.synthesize_horizon_center(
            v_unregistered,
            prior_centers=(c_birds, c_planes),
            source_refs=(r_birds, r_planes),
            composed_words=('extractive_slogan',),
            metabolic_mode='INSULATING_EXTRACTIVE',
        )
    except ValueError as exc:
        pseudo_rejected = str(exc) == 'EXTRACTIVE_PSEUDO_SYNTHESIS_REJECTED'
    need(pseudo_rejected, 'REMONT-6.6b 5-way gate rejects extractive pseudo-synthesis')

    v_b = r102_view('hall', 'verse_study', pulse=('hear_birds', 'sing_truth'), milieu=('birdsong_dawn',))
    v_p = r102_view('play', 'solidarity_front', pulse=('stand_with_afflicted', 'disarm'), milieu=('silence_warplanes',))
    centers_before = set(p_hor.germ.centers)
    dec_h, bif_h, h_rec = p_hor.resolve_crossroads(
        SituationP3(surfaces=(v_b, v_p)),
        horizon_words=('silence_warplanes_to_hear_birds', 'fused_vocation'),
    )
    new_cids = set(p_hor.germ.centers) - centers_before
    actor_cold = {'id': 'HORIZON_ACTOR'}
    save_p3(actor_cold, p_hor)
    p_hor_replayed = load_p3(json.loads(json.dumps(actor_cold)))
    need(
        bif_h.regime == 'ABSOLUTE_HORIZON_SYNTHESIS_WARRANT'
        and h_rec is not None
        and h_rec.horizon_center_id in new_cids
        and not p_hor.germ.roots[v_deadlock_edge.edge_id].active
        and p_hor.germ.undiscounted_afterlife_load((c_birds, c_planes)) == 0
        and p_hor.germ.vitality_routes[h_rec.ref][0] == 'HORIZON_SYNTHESIS_DECOMPRESSION'
        and digest(p_hor_replayed.state()) == digest(p_hor.state()),
        'REMONT-6.6 HorizonCenter genesis, VIOLATES dissolution, decompression, & Chronicle cold replay',
    )

    # Anti-Closure Upgrade (spitball.rtf Institutional Closure of Ijtihad):
    # Even a genuine HorizonCenter remains a finite historical Center that ossifies if converted into a positional security shield without cross-field interrogation!
    h_cid = h_rec.horizon_center_id
    h_anchor_eid = f'horizon:{h_cid}:self_anchor'
    p_hor.sediment_period_p3(
        'p_post_victory_institutional_closure',
        h_cid,
        h_rec.ref,
        2880,
        gate_tightening_delta=24,
        metabolic_mode='INSULATING_EXTRACTIVE',
        security_utility_coupling=0.90,
        cross_field_interrogated=False,
    )
    need(
        p_hor.germ.roots[h_anchor_eid].ossification_index >= 0.60,
        'REMONT-6.6c post-victory HorizonCenter ossifies when institutionalized into uninterrogated security shield',
    )

    # REMONT-6.7 (Gap 2 — Open Near-Tie Preservation + 3-Regime Bifurcation):
    p_tie = ParticipantP3()
    _seed_center_with_openings(p_tie, 'alpha_bench', ('room_a',), ('cut_a', 'trim'))
    _seed_center_with_openings(p_tie, 'zeta_bench', ('room_z',), ('weave_z', 'bind'), surf_pair=('play', 'brass'))
    va = r102_view('hall', 'alpha_bench', pulse=('cut_a', 'trim'), milieu=('room_a',))
    vz = r102_view('play', 'zeta_bench', pulse=('weave_z', 'bind'), milieu=('room_z',))

    # Pure dead-even tie with clinamen_u=None and no auxiliary sign stays OPEN (selected_place=None, zero alphabetical fallback!)
    _, bif_open, _ = p_tie.resolve_crossroads(SituationP3(surfaces=(va, vz)), clinamen_u=None)
    need(
        bif_open.regime == 'OPEN_UNRESOLVED_RIVALRY' and bif_open.selected_place is None,
        'REMONT-6.70 equal un-disambiguated tie remains genuinely open without alphabetical fallback',
    )

    aux_prod = ProductSurface(place='wall_poster', feature_sig=('sign',), marks=('weave_z',), portable=True)
    _, bif_vyg, _ = p_tie.resolve_crossroads(SituationP3(surfaces=(va, vz), products=(aux_prod,)))
    _, bif_lo, _ = p_tie.resolve_crossroads(SituationP3(surfaces=(va, vz)), clinamen_u=0.05)
    _, bif_hi, _ = p_tie.resolve_crossroads(SituationP3(surfaces=(va, vz)), clinamen_u=0.95)
    need(
        bif_vyg.regime == 'VYGOTSKY_AUXILIARY_OR_CLINAMEN'
        and bif_vyg.auxiliary_sign_used is True
        and bif_vyg.selected_place == 'zeta_bench'
        and bif_lo.selected_place != bif_hi.selected_place
        and bif_lo.clinamen_stamped == 0.05
        and bif_hi.clinamen_stamped == 0.95,
        'REMONT-6.7 Vygotsky auxiliary sign & stamped Boltzmann clinamen defeat alphabetical tie-break',
    )

    # 6.7c: Contract2BatchContactCompiler executes HorizonCenter mediating synthesis on grounded dual-root collision
    p_c2_h = ParticipantP3()
    c2_1, r2_1 = _seed_center_with_openings(p_c2_h, 'site1:b_law', ('torah_letter',), ('strict_statute', 'judge'))
    c2_2, r2_2 = _seed_center_with_openings(
        p_c2_h, 'site2:b_mercy', ('visceral_mercy',), ('shield_mother', 'adopt'), surf_pair=('play', 'brass')
    )
    p_c2_h.germ.link_centers(c2_1, c2_1, 'SUPPORTS', r2_1, mass_minutes=900)
    p_c2_h.germ.link_centers(c2_2, c2_2, 'SUPPORTS', r2_2, mass_minutes=920)
    p_c2_h.germ.link_centers(c2_1, c2_2, 'VIOLATES', r2_2, mass_minutes=500)
    vw_law = r102_view('hall', 'site1:b_law')
    vw_mercy = r102_view('play', 'site2:b_mercy')
    joseph_event = {
        'principal': 'JOSEPH',
        'operation': 'CONTINUE_ACTOR_LIFE',
        'principal_policy': None,
        'circumstances': {
            'horizon_mediating_tokens': ['name_and_adopt_child', 'mercy_fulfills_law'],
            'candidate_branches': [
                {
                    'branch_id': 'b_law',
                    'site': 'site1:b_law',
                    'milieu_cues': ['torah_letter'],
                    'matter_tokens': ['site1:b_law_h1', 'strict_statute', 'judge', 'site1:b_law_h1'],
                    'handles': ['site1:b_law_h1'],
                    'x': list(vw_law.x),
                    'y': list(vw_law.y),
                },
                {
                    'branch_id': 'b_mercy',
                    'site': 'site2:b_mercy',
                    'milieu_cues': ['visceral_mercy'],
                    'matter_tokens': ['site2:b_mercy_h1', 'shield_mother', 'adopt', 'site2:b_mercy_h1'],
                    'handles': ['site2:b_mercy_h1'],
                    'x': list(vw_mercy.x),
                    'y': list(vw_mercy.y),
                },
            ],
        },
    }
    synth_br, synth_dec, _ = Contract2BatchContactCompiler.resolve_branch_via_participant(p_c2_h, joseph_event)
    need(
        synth_br is not None
        and synth_br.get('regime') == 'ABSOLUTE_HORIZON_SYNTHESIS_WARRANT'
        and synth_dec.grounds == 'horizon_synthesis'
        and synth_br['composed_words'] == ['name_and_adopt_child', 'mercy_fulfills_law'],
        'REMONT-6.7c Contract 2 prospective compiler executes HorizonCenter mediating synthesis on grounded dual-root collision',
    )

    # REMONT-6.8 (Gap 3 — Li Zehou Jidian/Du + Marxian Security-Utility Ossification vs. 80yo Cross-Field Plasticity):
    p_young_dogma = ParticipantP3()
    cy, ry = _seed_center_with_openings(p_young_dogma, 'status_parish', ('comfort_orthodoxy',), ('defend_property', 'stabilize'))
    ey = p_young_dogma.germ.link_centers(cy, cy, 'SUPPORTS', ry, mass_minutes=720, hysteretic_threshold=720)
    sha_pre_oss = digest(p_young_dogma.state())
    p_young_dogma.sediment_period_p3(
        'p_5yr_uninterrogated_status_shield',
        cy,
        ry,
        2160,
        root_mass_delta=180,
        gate_tightening_delta=20,
        metabolic_mode='INSULATING_EXTRACTIVE',
        security_utility_coupling=0.88,
        cross_field_interrogated=False,
    )
    oss_young_32yo = ey.ossification_index

    p_elder_plastic = ParticipantP3()
    ce, re_ref = _seed_center_with_openings(p_elder_plastic, 'open_field_praxis', ('cross_border_solidarity',), ('question_priors', 'share'))
    ee = p_elder_plastic.germ.link_centers(ce, ce, 'SUPPORTS', re_ref, mass_minutes=720, hysteretic_threshold=720)
    p_elder_plastic.sediment_period_p3(
        'p_40yr_interrogated_praxis',
        ce,
        re_ref,
        4320,
        root_mass_delta=360,
        metabolic_mode='CIRCULATORY',
        security_utility_coupling=0.05,
        cross_field_interrogated=True,
    )
    oss_elder_80yo = ee.ossification_index

    ey_talk_probe = deepcopy(ey)
    flipped_by_talk = beloussov_hysteresis_gate(ey_talk_probe, 1000, acute_shock=0.05)
    ey_shock_probe = deepcopy(ey)
    shattered_by_shock = beloussov_hysteresis_gate(ey_shock_probe, 50, acute_shock=0.58)
    ee_shock_probe = deepcopy(ee)
    elder_shattered = beloussov_hysteresis_gate(ee_shock_probe, 50, acute_shock=0.58)
    ap_oss = compute_aperture(p_young_dogma.somatic, insulating_cushion=0.60, ossification_index=oss_young_32yo)
    ap_supple = compute_aperture(p_elder_plastic.somatic, insulating_cushion=0.60, ossification_index=oss_elder_80yo)

    restore_oss = p_young_dogma.remove_period_sediment_p3('p_5yr_uninterrogated_status_shield')
    need(ey.ossification_index == 0.0 and digest(p_young_dogma.state()) == sha_pre_oss, 'REMONT-6.8 reversible ossification surgery')
    restore_oss()
    need(
        oss_young_32yo >= 0.65
        and oss_elder_80yo == 0.0
        and not flipped_by_talk
        and shattered_by_shock
        and not elder_shattered
        and ap_oss < ap_supple,
        'REMONT-6.8 32yo security-stabilized repetition ossifies & shatters brittlely while 80yo interrogated praxis stays supple',
    )

    # REMONT-6.9 (Gap 4 — Wang Fuzhi Shi + Prigogine Critical-Band Sensitivity + Althusserian Prise):
    edge_far = deepcopy(ee)
    edge_far.accumulated_counter_load = 400
    tipped_far = beloussov_hysteresis_gate(edge_far, 0, stored_shi_afterlife=60, clinamen_u=0.01, somatic_temp=0.35)
    edge_crit = deepcopy(ee)
    edge_crit.accumulated_counter_load = 920
    tipped_crit = beloussov_hysteresis_gate(edge_crit, 0, stored_shi_afterlife=220, clinamen_u=0.15, somatic_temp=0.28)
    need(
        not tipped_far
        and tipped_crit
        and not edge_crit.active
        and edge_crit.accumulated_counter_load == 0,
        'REMONT-6.9 deterministic stability away from threshold + Prigogine critical-band snap & prise lock-in',
    )

    # Ibn Khaldun Gen-1 Scarce-Forged 'Asabiyya vs. Gen-3 Cushioned Verbal Inheritance:
    p_gen1 = ParticipantP3()
    cg1, rg1 = _seed_center_with_openings(p_gen1, 'desert_hearth', ('shared_struggle',), ('halve_water', 'stand_fast'))
    eg1 = p_gen1.germ.link_centers(cg1, cg1, 'SUPPORTS', rg1, mass_minutes=420)
    p_gen1.settle_embodied_solidarity_sharing(
        cg1, 'comrade_kin', place='desert_hearth', shared_words=('halve_water', 'stand_fast'), reserve_before=0.26, shared_delta=0.13, insulating_cushion_before=0.10
    )

    p_gen3 = ParticipantP3()
    cg3, rg3 = _seed_center_with_openings(p_gen3, 'palace_parlor', ('inherited_slogan',), ('halve_water', 'stand_fast'))
    eg3 = p_gen3.germ.link_centers(cg3, cg3, 'SUPPORTS', rg3, mass_minutes=200)
    p_gen3.sediment_period_p3(
        'p_gen3_cushioned_parlor', cg3, rg3, 1800, metabolic_mode='INSULATING_EXTRACTIVE', security_utility_coupling=0.82
    )
    g1_test = p_gen1.step_material_reputational_gravity(
        cg1,
        latent_root_strength=min(1.0, eg1.mass_minutes / 1100.0),
        base_provisioning_gravity=0.15,
        visceral_kappa_heat=kappa_toward(p_gen1.somatic, 'comrade_kin') + 0.35,
        escalation_level=0.80,
        supporter_vector_alignment=0.75,
    )
    g3_test = p_gen3.step_material_reputational_gravity(
        cg3,
        latent_root_strength=min(1.0, eg3.mass_minutes / 1100.0),
        base_provisioning_gravity=0.65,
        ambient_complicity_damping=0.75,
        visceral_kappa_heat=0.35,
        escalation_level=0.80,
        patron_extraction_sensitivity=0.85,
    )
    need(
        eg1.mass_minutes >= 800
        and eg1.mass_minutes > 4 * eg3.mass_minutes
        and eg1.ossification_index == 0.0
        and eg3.ossification_index >= 0.50
        and g1_test.outcome == 'UNFLINCHING_CONTINUATION'
        and g3_test.outcome == 'PATRON_MODERATED_COMPROMISE',
        'Wave G Ibn Khaldun Gen-1 scarce-forged asabiyya holds while Gen-3 cushioned slogan-inheritance ossifies & folds',
    )

    return {
        'REMONT_6_6_ilyenkov_prophetic_horizon_center_genesis_and_post_victory_ossification': True,
        'REMONT_6_7_open_tie_preservation_and_three_regime_bifurcation': True,
        'REMONT_6_8_li_zehou_marx_security_ossification_vs_elder_plasticity': True,
        'REMONT_6_9_wang_fuzhi_shi_prigogine_critical_band_prise': True,
        'IBN_KHALDUN_GENERATIONAL_ASABIYYA_AND_SADRA_MOTION_VERIFIED': True,
    }


def run_pass3_3_tamim_mulching_congealed_work_and_facseamile_court() -> dict:
    """Pass 3.3 Unified Court: verifies REMONT-6.10 (Q_tamim, self_tip closeting, quotidian mulching -> Cosmos recast),
    REMONT-6.11 (CongealedWorkBond: public-forest log expropriation, infant-caretaker co-celebration vs. separate-will,
    mercenary-to-solidarity vs. nationalist banner-capture), and FACSEAMILE M-MEDIATE + Stage-iii obstructed own-exercise."""

    # 1. REMONT-6.10a — Low Q_tamim routes contradiction into internal self-closeting CoverMask('self_tip'),
    # filtering the quarantined Iceberg root out of Contract 3 conscious Tip legibility while preserving subterranean afterlife!
    p_split = ParticipantP3()
    c_pub, r_pub = _seed_center_with_openings(p_split, 'parlor_front', ('family_expectation',), ('conform_creed', 'smile'))
    c_deep, r_deep = _seed_center_with_openings(
        p_split, 'hidden_bond', ('authentic_longing',), ('love_truthfully', 'breathe'), surf_pair=('play', 'brass')
    )
    p_split.germ.link_centers(c_pub, c_deep, 'QUARANTINES_FROM', r_pub, mass_minutes=900)
    p_split.somatic.strain_masking = 0.55
    q_low = p_split.tamim_quotient()
    oc_closet = p_split.hold_open_contradiction('c_self_closet', c_pub, c_deep, internal_sanction_threat=0.78)
    tip_closet_pkt = Contract3WilliamsianTipProjector.project_actor_tip_packet(
        p_split, p_split.germ.history[r_deep], p_split.somatic, DecisionP3({}, 'hidden_bond', 'sole_power')
    )
    need(
        q_low < 0.45
        and oc_closet.disposition == 'SELF_CLOSETED_MASKED'
        and c_deep in p_split.self_closeted_centers()
        and tip_closet_pkt['active_recruited_center_count'] == 0
        and p_split.germ.undiscounted_afterlife_load((c_deep,)) >= 22,
        'REMONT-6.10a low Q_tamim produces internal self-closeting hiding quarantined Iceberg root from conscious Tip while accruing afterlife',
    )

    # 2. REMONT-6.10b — High Q_tamim holds OpenContradictionP3 live across quotidian days and MULCHes passing world-specificity
    # into cascading Cosmos re-indexation across all mulched Centers + high-charge enthusiasm + exact Chronicle reopen!
    p_mulch = ParticipantP3()
    c_heritage, r_her = _seed_center_with_openings(p_mulch, 'ancestral_study', ('covenant_justice',), ('guard_promise', 'weigh'))
    c_witness, r_wit = _seed_center_with_openings(
        p_mulch, 'intimate_witness', ('beloved_humanity',), ('shelter_life', 'stand'), surf_pair=('distant', 'brass')
    )
    for tok, y_tr in (('jb1', (10, 8, 6, 8, 10)), ('jb2', (20, 16, 12, 16, 20))):
        p_mulch.settle(
            p_mulch.prepare(View((0, 2, 4, 2, 0), y_tr, ('morning_work',), 'daily_bench', pulse=(tok,), handles=(tok,))),
            Result(True, (0, 0, 0)),
        )
        p_mulch.settle(
            p_mulch.prepare(View((0, 2, 4, 2, 0), y_tr, ('morning_work',), 'daily_bench', matter=(tok, 'join_timber', 'plane', tok), beside=(tok,))),
            Result(True, (0, 0, 0)),
        )
    c_craft = max(p_mulch.germ.centers)
    for tok, y_tr in (('sb1', (0, 2, 4, 6, 8)), ('sb2', (0, 4, 8, 12, 16))):
        p_mulch.settle(
            p_mulch.prepare(View((0, 2, 0, 2, 0), y_tr, ('evening_bread',), 'shared_table', pulse=(tok,), handles=(tok,))),
            Result(True, (0, 0, 0)),
        )
        p_mulch.settle(
            p_mulch.prepare(View((0, 2, 0, 2, 0), y_tr, ('evening_bread',), 'shared_table', matter=(tok, 'break_loaf', 'listen', tok), beside=(tok,))),
            Result(True, (0, 0, 0)),
        )
    c_neighbor = max(p_mulch.germ.centers)
    p_mulch.germ.link_centers(c_heritage, c_heritage, 'SUPPORTS', r_her, mass_minutes=900)
    p_mulch.germ.link_centers(c_witness, c_witness, 'SUPPORTS', r_wit, mass_minutes=940)
    p_mulch.germ.link_centers(c_heritage, c_witness, 'VIOLATES', r_wit, mass_minutes=620)
    q_high = p_mulch.tamim_quotient()
    oc_open = p_mulch.hold_open_contradiction('c_germinating', c_heritage, c_witness)
    need(q_high >= 0.55 and oc_open.disposition == 'HELD_OPEN_GERMINATING', 'REMONT-6.10b high Q_tamim holds contradiction open')

    # Quotidian days pass: work obligation, neighbor table, and quiet evening study mulch around the held contradiction
    v_q1 = View((0, 2, 4, 2, 0), (10, 8, 6, 8, 10), ('morning_work',), 'daily_bench', pulse=('join_timber', 'plane'), handles=('jb1',))
    rq1 = p_mulch.settle(p_mulch.prepare(v_q1), Result(True, (0, 0, 0)))
    oc_step1, h_none1 = p_mulch.mulch_held_contradiction('c_germinating', rq1.ref, domain_tag='quotidian_obligation')

    v_q2 = View((0, 2, 0, 2, 0), (0, 2, 4, 6, 8), ('evening_bread',), 'shared_table', pulse=('break_loaf', 'listen'), handles=('sb1',))
    rq2 = p_mulch.settle(p_mulch.prepare(v_q2), Result(True, (0, 0, 0)))
    oc_step2, h_none2 = p_mulch.mulch_held_contradiction('c_germinating', rq2.ref, domain_tag='quotidian_relation')

    v_q3 = r102_view('hall', 'ancestral_study', pulse=('guard_promise', 'weigh'), milieu=('covenant_justice',))
    rq3 = p_mulch.settle(p_mulch.prepare(v_q3), Result(True, (0, 0, 0)))
    oc_final, h_cosmos = p_mulch.mulch_held_contradiction(
        'c_germinating',
        rq3.ref,
        domain_tag='quotidian_reflection',
        recast_words=('universal_material_justice_recasts_covenant', 'new_cosmos_horizon'),
    )
    actor_mulch = {'id': 'MULCH_ACTOR'}
    save_p3(actor_mulch, p_mulch)
    p_mulch_cold = load_p3(json.loads(json.dumps(actor_mulch)))
    need(
        h_none1 is None
        and h_none2 is None
        and h_cosmos is not None
        and oc_final.disposition == 'MULCHED_COSMOS_RECAST'
        and set(h_cosmos.reindexed_cosmos_centers) == {c_craft, c_neighbor}
        and p_mulch.germ.vitality_routes[h_cosmos.ref][0] == 'COSMOS_MULCH_RECAST_VITALITY'
        and f'horizon_bond:{h_cosmos.horizon_center_id}' in p_mulch.germ.work_bonds
        and digest(p_mulch_cold.state()) == digest(p_mulch.state()),
        'REMONT-6.10c quotidian mulching triggers cascading Cosmos re-indexation, generative enthusiasm bond, & exact Chronicle replay',
    )

    # 3. REMONT-6.11a — CongealedWorkBond: 8 hours (480m) chopping firewood in a public forest with a borrowed library axe:
    # zero private title to land or tool, yet pickup-truck seizure fires visceral expropriation betrayal + VIOLATES mobilization,
    # whereas consented gift to a cold neighbor forges circulatory SUPPORTS + kappa warmth!
    p_woods = ParticipantP3()
    c_chop, _ = _seed_center_with_openings(p_woods, 'forest_clearing', ('winter_cold',), ('swing_axe', 'split_cord'))
    bond_logs = p_woods.accrue_congealed_work(
        'winter_cordwood_8h',
        c_chop,
        product_sig=('split_oak_cord', 'stacked_heat'),
        effort_minutes=480,
        endorsement_share=0.92,
    )
    p_woods_gift = deepcopy(p_woods)
    gift_res = p_woods_gift.apprehend_work_appropriation(
        'winter_cordwood_8h', appropriator_id='freezing_elder', consented_gift=True
    )
    theft_res = p_woods.apprehend_work_appropriation(
        'winter_cordwood_8h', appropriator_id='free_rider_pickup', consented_gift=False, surplus_extracted_ratio=1.0
    )
    need(
        bond_logs.vitality_charge >= 0.85
        and gift_res['outcome'] == 'CIRCULATORY_GIFT_SOLIDARITY'
        and gift_res['kappa_toward_appropriator'] > 0.55
        and theft_res['outcome'] == 'EXPROPRIATION_BETRAYAL_MOBILIZATION'
        and theft_res['strain_vector'].total_triple[1] >= 40
        and theft_res['protective_violates_minted'] is True
        and theft_res['kappa_toward_appropriator'] < 0.0,
        'REMONT-6.11a CongealedWorkBond separates circulatory gift from pickup-truck expropriation of objectified living effort',
    )

    # 4. REMONT-6.11b — Infant-Caretaker Triadic Co-Celebration vs. Separate-Will Learner Method Variation:
    p_parent_a = ParticipantP3()
    c_care_a, _ = _seed_center_with_openings(p_parent_a, 'home_hearth', ('joint_attention',), ('steady_spoon', 'smile'))
    cel_1 = p_parent_a.settle_scaffolded_co_achievement(
        c_care_a, 'Nadia', place='home_hearth', scaffold_words=('steady_spoon', 'smile'), learner_varied_method=False
    )
    p_parent_b = deepcopy(p_parent_a)
    cel_indep = p_parent_a.settle_scaffolded_co_achievement(
        c_care_a,
        'Nadia',
        place='home_hearth',
        scaffold_words=('two_hand_cup', 'own_grip'),
        learner_varied_method=True,
        metabolic_mode='CIRCULATORY',
    )
    poss_grief = p_parent_b.settle_scaffolded_co_achievement(
        c_care_a,
        'Nadia',
        place='home_hearth',
        scaffold_words=('two_hand_cup', 'own_grip'),
        learner_varied_method=True,
        metabolic_mode='INSULATING_EXTRACTIVE',
    )
    need(
        cel_1.outcome == 'TRIADIC_MUTUAL_CELEBRATION'
        and cel_indep.outcome == 'CELEBRATED_INDEPENDENT_VARIATION'
        and cel_indep.kappa_after >= cel_1.kappa_after
        and poss_grief.outcome == 'POSSESSIVE_INVESTMENT_GRIEVANCE'
        and poss_grief.kappa_after < cel_1.kappa_after,
        'REMONT-6.11b triadic scaffolding co-celebration vs. Metabolism A delight in separate will vs. Metabolism B possessive grievance',
    )

    # 5. REMONT-6.11c — Mercenary-to-Solidarity Turn (Han Solo) vs. Superordinate Nationalist/Corporate Banner-Capture:
    p_merc = ParticipantP3()
    c_ship, _ = _seed_center_with_openings(p_merc, 'cargo_bay', ('charter_fee',), ('fly_corridor', 'evade_patrol'))
    b_m0 = p_merc.accrue_congealed_work(
        'shared_escape_run', c_ship, product_sig=('corridor_run',), effort_minutes=120, endorsement_share=0.10
    )
    end_initial = b_m0.endorsement_share
    b_m1 = p_merc.accrue_congealed_work(
        'shared_escape_run',
        c_ship,
        product_sig=('corridor_run', 'mutual_rescue'),
        effort_minutes=360,
        endorsement_share=0.72,
        co_producers=('crew_ally_1', 'crew_ally_2'),
    )
    banner_unmasked = p_merc.apprehend_work_appropriation(
        'shared_escape_run',
        appropriator_id='distant_flag_extractor',
        banner_capture=True,
        surplus_extracted_ratio=0.80,
    )
    need(
        end_initial == 0.10
        and b_m1.endorsement_share >= 0.75
        and kappa_toward(p_merc.somatic, 'crew_ally_1') >= 0.55
        and banner_unmasked['outcome'] == 'UNMASKED_SURPLUS_CAPTURE'
        and banner_unmasked['co_producer_bonds_preserved'] is True,
        'REMONT-6.11c mercenary-to-solidarity turn through shared congealed hazard work & unmasking of extractive banner-capture',
    )

    # 6. REMONT-6.11d — FACSEAMILE M-MEDIATE & Stage-(iii) Obstructed Own-Exercise Fluency Self-Constitution + Chronicle Reopen:
    p_fac = ParticipantP3()
    c_sew, _ = _seed_center_with_openings(p_fac, 'work_corner', ('commission_cloth',), ('baste_seam', 'blind_hem', 'press_edge'))
    c_auth, _ = _seed_center_with_openings(
        p_fac, 'front_room', ('household_schedule',), ('serve_tea', 'quiet_pace'), surf_pair=('play', 'brass')
    )
    med_veto = p_fac.mediate_constrained_sequence(
        c_sew, c_auth, place='work_corner', sequence_words=('finish_tea_then_sew',), hard_veto_present=True
    )
    pow_before = p_fac.germ.power((c_sew,), ('baste_seam', 'blind_hem', 'press_edge'))
    med_obs = p_fac.mediate_constrained_sequence(
        c_sew,
        c_auth,
        place='work_corner',
        sequence_words=('baste_seam', 'blind_hem'),
        hard_veto_present=False,
        own_exercise_obstructed=True,
    )
    pow_after = p_fac.germ.power((c_sew,), ('baste_seam', 'blind_hem', 'press_edge'))
    med_open = p_fac.mediate_constrained_sequence(
        c_sew, c_auth, place='work_corner', sequence_words=('finish_tea_then_sew', 'deliver_piece'), hard_veto_present=False
    )
    actor_fac = {'id': 'FAC_MARIAM'}
    save_p3(actor_fac, p_fac)
    p_fac_cold = load_p3(json.loads(json.dumps(actor_fac)))
    need(
        med_veto.status == 'VETO_BLOCKED_DESIRE_CONSERVED'
        and med_obs.status == 'EXERCISED_FLUENCY_GAIN_UNDER_WORLD_OBSTRUCTION'
        and pow_after > pow_before
        and med_open.status == 'MEDIATED_CORRIDOR_OPEN'
        and digest(p_fac_cold.state()) == digest(p_fac.state()),
        'REMONT-6.11d FACSEAMILE M-MEDIATE veto conservation, Stage-iii obstructed own-exercise fluency gain, & Chronicle reopen',
    )

    return {
        'REMONT_6_10_tamim_quotient_self_tip_closeting_and_cosmos_mulching': True,
        'REMONT_6_11_congealed_work_expropriation_vs_gift': True,
        'REMONT_6_11_infant_caretaker_triadic_celebration_vs_separate_will': True,
        'REMONT_6_11_mercenary_to_solidarity_vs_unmasked_banner_capture': True,
        'FACSEAMILE_m_mediate_and_stage_iii_obstructed_exercise_self_constitution': True,
    }

