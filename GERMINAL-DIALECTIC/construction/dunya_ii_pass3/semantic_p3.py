"""Pass 3.1 Remont SparseSemanticBoundaryP3 & the 3 LIVE-GENFERENCE ECONOMY R3 x C89 (inference_handoffs.py) Lowering Compilers.

Zero crusty forms-era psychology monolith imports; mundane formation floor coupled endogenously via compute_endogenous_routine_share.
"""
from copy import deepcopy

from astra_engage_iii import (
    DecisionP3,
    ParticipantP3,
    PrivateTipAct,
    ProductSurface,
    SituationP3,
    SomaticEnvelopeP3,
    StrainVector,
)
from germ import Receipt, View, digest
from um_sorok_organism.inference_handoffs import (
    HANDOFFS,
    InferenceProfile,
    active_handoffs,
    compile_wire,
    expand_adult_history_decisions,
    expand_checkpoint_principal_decisions,
    expand_development_decisions,
    parent_decision_instructions,
    parent_response_abi,
)

from .organism_p3 import compute_endogenous_routine_share

FORBIDDEN_ABSTRACT_IDEOLOGY_NOUNS = frozenset({
    'liberalism',
    'conservatism',
    'marxism',
    'capitalism',
    'socialism',
    'shia_islam',
    'sunni_islam',
    'evangelicalism',
    'zionism',
    'fascism',
})

FORBIDDEN_PREAUTHORED_MIND_KEYS = frozenset({
    'forced_feeling',
    'mind_delta',
    'winning_emotion',
    'guaranteed_reaction',
    'psyche_override',
})

FORBIDDEN_MIND_PHRASES = (
    'she feels grateful',
    'he feels grateful',
    'friendship strengthened',
    'decides to convert',
    'automatically forgives',
)


class SparseSemanticBoundaryP3:
    """Fix B2-f & AD-14: 0% calls on routine beats; invokes strictly on clash | rivalry | breakthrough | reopen_warrant."""

    def __init__(self):
        self.call_count: int = 0
        self.warrant_count = 0
        self.routine_skipped_count: int = 0
        self.history: list[dict] = []

    def should_invoke(
        self,
        p: ParticipantP3,
        decision: DecisionP3,
        warrant: dict | None = None,
    ) -> bool:
        if decision.warrant_packet or warrant is not None:
            return True
        return p.packet_p3() is not None

    def dispatch_if_warranted(
        self,
        p: ParticipantP3,
        decision: DecisionP3,
        warrant: dict | None = None,
        *,
        handler=None,
    ) -> dict | None:
        if not self.should_invoke(p, decision, warrant):
            self.routine_skipped_count += 1
            return None
        pkt = p.packet_p3(rehearsal_open=bool(warrant))
        self.warrant_count += 1
        if handler is None:
            return {'packet_digest': digest(pkt) if pkt else None}
        self.call_count += 1
        out = handler(pkt, decision, warrant)
        self.history.append({'call_index': self.call_count, 'grounds': decision.grounds, 'warrant': bool(warrant)})
        return out


class Contract1FieldAbducer:
    """Contract 1 (C89 ADULT_ABDUCTION + ADULT_BOUNDED_HISTORY): concrete-person primary mediation, Cookout polyphony, & endogenous 4-variable routine floor."""

    @staticmethod
    def validate_and_expand(packet: dict, response: dict, survey_answers: dict) -> dict:
        profile = InferenceProfile(
            'DEEPSEEK',
            'deepseek-chat',
            'https://api.deepseek.com/chat/completions',
            'DEEPSEEK_CHAT',
            adult_scaffold=True,
            blind_scaffold=True,
        )
        abi = parent_response_abi(profile, 'adult_constructor', packet)
        if abi != 'ADULT_BOUND_PERIODS_V1':
            raise ValueError('CONTRACT1_ABI_MISMATCH')
        expanded = expand_adult_history_decisions(packet, response)
        plan = expanded['historical_organization']
        # Only derived technical identifiers must be free of literal targets.
        for entry in plan['formations'] + plan['periods']:
            identifier = str(entry.get('form',entry)['id']).casefold()
            if any(str(v).casefold() == identifier for v in survey_answers.values()):
                raise ValueError('UNBLINDED_IDENTIFIER')

        constraints = packet['issued_practice_constraints']
        question_keys = {str(k).casefold() for k in survey_answers}

        # 1. Law L15 Concrete-Person Primary Mediation Gate (periods starting before age 12 must bind concrete kin/mentor anchor)
        child_period_ids: set[str] = set()
        total_dose = 0.0
        mundane_dose = 0.0
        for per in plan['periods']:
            c = constraints[per['constraint_ref']]
            dose = (per['end_age_day'] - per['start_age_day']) * float(per['participation_fraction'])
            total_dose += dose
            if c['operation'] in ('WORK', 'PRACTICE', 'EAT', 'REST', 'CARE', 'MOVE', 'JOIN', 'SING', 'REPAIR', 'MAKE_OBJECT'):
                mundane_dose += dose
            if per['start_age_day'] < 12 * 365:
                child_period_ids.add(per['id'])
                cues_lower = {str(t).casefold() for t in c['cue_terms']}
                has_concrete_person = any(
                    (tok.startswith('concrete_kin_') and bool(tok[13:].strip('_ ')))
                    or (tok.startswith('caregiver_') and bool(tok[10:].strip('_ ')))
                    or tok.endswith('_elder')
                    or tok.endswith('_aunt')
                    or tok.endswith('_parent')
                    or tok.endswith('_mentor')
                    for tok in cues_lower
                )
                if not has_concrete_person:
                    raise ValueError('LAW_L15_MISSING_CONCRETE_PERSON_PRIMARY_MEDIATION')
                if cues_lower & FORBIDDEN_ABSTRACT_IDEOLOGY_NOUNS:
                    raise ValueError('LAW_L15_PREMATURE_ABSTRACT_IDEOLOGY_IN_CHILDHOOD')

        # 2. Zero survey question-key leakage & childhood formation check
        for fm in plan['formations']:
            f = fm['form']
            cues_lower = {str(x).casefold() for x in f.get('cues', ())}
            if cues_lower & question_keys or str(f.get('object', '')).casefold() in question_keys:
                raise ValueError('CONTRACT1_SURVEY_KEY_LEAK')
            if set(fm['period_refs']) <= child_period_ids and (cues_lower & FORBIDDEN_ABSTRACT_IDEOLOGY_NOUNS):
                raise ValueError('LAW_L15_CHILDHOOD_ABSTRACT_FORMATION_FORBIDDEN')

        # 3. Law L14 Intra-group Cookout Polyphony (>= 2 formations with >= 1 non-trivial tension/competition relation)
        if len(plan['formations']) < 2 or not plan['relations']:
            raise ValueError('LAW_L14_MISSING_INTRA_GROUP_POLYPHONY')

        # 4. Remont 6.1: Endogenous 4-variable mundane formation floor (replaces flat hardcoded 0.70 blanket threshold!)
        dunya_env = packet.get('dunya_envelope') or {}
        endogenous_bounds = compute_endogenous_routine_share(
            subsistence_care_burden=float(dunya_env.get('subsistence_care_burden', 0.55)),
            hazard_volatility=float(dunya_env.get('hazard_volatility', 0.08)),
            insulating_cushion=float(dunya_env.get('insulating_cushion', 0.35)),
            root_collision_or_renunciation=float(dunya_env.get('root_collision_or_renunciation', 0.10)),
        )
        required_floor = endogenous_bounds['min_mundane_formation_floor']
        if total_dose <= 0 or (mundane_dose / total_dose) < required_floor:
            raise ValueError(f'BRAKE_B1_INSUFFICIENT_MUNDANE_LIFE_SHARE:{required_floor}')

        expanded['endogenous_routine_bounds'] = endogenous_bounds
        return expanded


class Contract2BatchContactCompiler:
    """Contract 2 (C89 PROSPECTIVE_HISTORY + ROUTINE_HYPERCOMPRESSION): B+1 batching & PR #1484 Anti-Sovereignty Guard."""

    @staticmethod
    def validate_prospective_batch(response: dict, *, mode: str = 'ORDINARY') -> list[dict]:
        if type(response) is not dict or set(response) != {'retrospective', 'prospective'}:
            raise ValueError('HANDOFF_CHECKPOINT_DECISIONS_SHAPE')
        if mode == 'TERMINAL':
            if response['prospective'] is not None:
                raise ValueError('HANDOFF_TERMINAL_PROSPECTIVE_NOT_NULL')
            return []
        prospective = response['prospective']
        if type(prospective) is not list or not (3 <= len(prospective) <= 5):
            raise ValueError('HANDOFF_PROSPECTIVE_COUNT')
        for idx,event in enumerate(prospective):
            Contract2BatchContactCompiler.validate_event(event,idx)
        return deepcopy(prospective)

    @staticmethod
    def validate_event(event_row,idx=0):
        def check_keys(obj):
            if isinstance(obj,dict):
                if set(obj) & (FORBIDDEN_PREAUTHORED_MIND_KEYS | {'force_winner'}):
                    raise ValueError('PR_1484_PREAUTHORED_MIND_KEY_REJECTED')
                for child in obj.values():
                    check_keys(child)
            elif isinstance(obj,list):
                for child in obj:
                    check_keys(child)

        check_keys(event_row)
        if not isinstance(event_row,dict) or not isinstance(event_row.get('circumstances'),dict):
            raise ValueError('HANDOFF_BAD_EVENT_ROW')
        if event_row.get('principal_policy') is not None:
            pol = event_row['principal_policy']
            if isinstance(pol, dict) and pol.get('force_winner'):
                raise ValueError('PR_1484_SOVEREIGN_POLICY_FORBIDDEN')
        circ = event_row.get('circumstances', {})
        branches = circ.get('candidate_branches')
        if type(branches) is not list or not (2 <= len(branches) <= 4):
            raise ValueError(f'PR_1484_REQUIRES_2_TO_4_CANDIDATE_BRANCHES_AT_{idx}')
        def check_tokens(tokens):
            if not isinstance(tokens, (tuple, list)) or any(type(t) is not str for t in tokens):
                raise ValueError('INVALID_SURFACE_TOKENS')

        check_tokens(circ.get('horizon_mediating_tokens', ()))
        seen_ids = set()
        for br in branches:
            if type(br) is not dict or 'branch_id' not in br or 'site' not in br:
                raise ValueError('PR_1484_INVALID_BRANCH_SURFACE')
            if type(br['site']) is not str:
                raise ValueError('INVALID_SURFACE_SITE')
            for key in ('milieu_cues', 'matter_tokens', 'handles'):
                check_tokens(br.get(key, ()))
            if 'product_surface' in br:
                if type(br['product_surface']) is not dict:
                    raise ValueError('INVALID_PRODUCT_SURFACE')
                check_tokens(br['product_surface'].get('marks', ()))
            if br['branch_id'] in seen_ids:
                raise ValueError('PR_1484_DUPLICATE_BRANCH_ID')
            seen_ids.add(br['branch_id'])
            if set(br) & FORBIDDEN_PREAUTHORED_MIND_KEYS:
                raise ValueError('PR_1484_PREAUTHORED_MIND_KEY_REJECTED')
            raw_text = repr(br).casefold()
            if any(phrase in raw_text for phrase in FORBIDDEN_MIND_PHRASES):
                raise ValueError('PR_1484_PREBAKED_PSYCHOLOGICAL_VERDICT_REJECTED')

    @staticmethod
    def resolve_branch_via_participant(
        p: ParticipantP3,
        event_row: dict,
        *,
        somatic: SomaticEnvelopeP3 | None = None,
        clinamen_u: float | None = None,
        horizon_synthesis_words: tuple[str, ...] | None = None,
    ) -> tuple[dict | None, DecisionP3, tuple[int, ...]]:
        """AD-01..AD-04, AD-08 & Remont 6.7: preserves null open rivalry on un-disambiguated ties; routes warranted dual-root collisions or stamped clinamen via 3-Regime Bifurcation."""
        from dataclasses import replace

        Contract2BatchContactCompiler.validate_event(event_row)
        branches = event_row['circumstances']['candidate_branches']
        views: list[View] = []
        products: list[ProductSurface] = []
        by_place: dict[str, dict] = {}
        for br in branches:
            key = str(br['site']) + '/' + digest({k: v for k, v in br.items() if k != 'branch_id'})
            place = key
            while place in by_place:
                place += '/'
            by_place[place] = br
            milieu = tuple(br.get('milieu_cues', ()))
            matter = tuple(br.get('matter_tokens', ()))
            handles = tuple(br['handles']) if 'handles' in br else ((matter[0],) if matter else None)
            x_tr = tuple(br.get('x', (0, 2, 0, 2)))
            y_tr = tuple(br.get('y', (0, 1, 2, 3)))
            if 'product_surface' in br:
                ps_raw = br['product_surface']
                ps = ProductSurface(
                    place=place,
                    feature_sig=tuple(ps_raw.get('feature_sig', ())),
                    marks=tuple(ps_raw.get('marks', ())),
                    portable=bool(ps_raw.get('portable', False)),
                )
                products.append(ps)
                if not matter:
                    matter = ps.marks
            views.append(View(x_tr, y_tr, milieu, place, matter=matter, handles=handles))
        sit = SituationP3(surfaces=tuple(views), products=tuple(products))
        env = somatic or p.somatic
        decision = p.engage(sit, somatic=env)
        chosen_place = decision.selected
        if chosen_place is None:
            mediating_tokens = horizon_synthesis_words or tuple(
                event_row['circumstances'].get('horizon_mediating_tokens', ())
            )
            if clinamen_u is None and not mediating_tokens and not products:
                return None, decision, ()
            bif = p.ruh.classify_bifurcation_regime(
                p.germ,
                decision.attempts,
                sit,
                env,
                clinamen_u=clinamen_u,
            )
            decision = replace(decision, bifurcation=bif)
            if bif.warrant_horizon_synthesis and mediating_tokens and len(bif.colliding_centers) >= 2:
                c1, c2 = bif.colliding_centers[:2]
                srefs = tuple(
                    p.germ.centers[cid].exercise[-1]
                    for cid in (c1, c2)
                    if cid in p.germ.centers and p.germ.centers[cid].exercise
                )
                h_rec = p.synthesize_horizon_center(
                    views[0],
                    prior_centers=(c1, c2),
                    source_refs=srefs,
                    composed_words=mediating_tokens,
                )
                synth_branch = {
                    'branch_id': f'horizon_{h_rec.horizon_center_id}',
                    'site': str(branches[0]['site']),
                    'regime': bif.regime,
                    'horizon_center_id': h_rec.horizon_center_id,
                    'finite_prior_centers': list(h_rec.finite_prior_centers),
                    'composed_words': list(h_rec.composed_words),
                }
                collateral = tuple(
                    c
                    for c in p.germ.propagate_cross_place_orientation(
                        len(p.germ.history), (h_rec.horizon_center_id,), threat_salience=0.60
                    )
                    if c != h_rec.horizon_center_id
                )
                return synth_branch, replace(decision, grounds='horizon_synthesis', warrant_packet=True), collateral
            if bif.selected_place is None:
                return None, decision, ()
            chosen_place = bif.selected_place
        chosen_branch = by_place[chosen_place]
        active_via = decision.attempts[chosen_place].motion.via
        collateral = tuple(
            c
            for c in p.germ.propagate_cross_place_orientation(len(p.germ.history), active_via, threat_salience=0.60)
            if c not in active_via
        )
        return chosen_branch, decision, collateral


class Contract3WilliamsianTipProjector:
    """Contract 3 (C89 PRIVATE_SELF_LANGUAGE / LEXICAL_REALIZATION / OUTWARD_SURFACE): SOROK 101 5-layer epistemic segregation."""

    FORBIDDEN_LEAK_KEYS = frozenset({
        'dormant_centers',
        'subordinates_as_capital_edges',
        'repressed_selbstfeindschaft',
        'hidden_reason',
        'analyst_provenance',
        'other_actor_private_state',
        'true_vigilance_wm',
    })

    @classmethod
    def project_actor_tip_packet(
        cls,
        p: ParticipantP3,
        r: Receipt,
        somatic: SomaticEnvelopeP3,
        decision: DecisionP3,
    ) -> dict:
        """Layer (i): physically omits dormant centers, extraction edges, repressed Selbstfeindschaft, and true WM under gauge blindness."""
        recruited = set(r.motion.via) | set(r.motion.blocked)
        cross_slices = p._slices_cross_era(r, max_local=3, max_cross_era=2)
        remembered = cross_slices['sources'][:5] if cross_slices else []
        felt_fatigue = (
            'alert_and_capable'
            if somatic.metacognitive_gauge < 0.50
            else ('worn' if somatic.vigilance_wm < 0.45 else 'steady')
        )
        closeted = p.self_closeted_centers()
        visible_recruited = recruited - closeted
        hidden = p.self_hidden(r)
        issued = r.issued
        if hidden and not any(
            row.get('self_directed') and row['endorsed_center'] in recruited & closeted
            and row.get('mask_source_center') not in closeted
            and tuple(row['public_words']) == r.issued
            for row in p.cover_log
        ):
            issued = ()
        tags = {
            tag for oc in p.germ.open_contradictions.values()
            if oc.cosmos_horizon_center == r.ref for tag in oc.mulched_domains
        }
        packet = {
            'layer': 'I_FELT_ACCESSIBLE_MATERIAL',
            'receipt_ref': r.ref,
            'place': r.view.place,
            'perceived_milieu': [cue for cue in r.view.milieu if cue not in tags],
            'issued_tokens': list(issued),
            'felt_somatic_changes': [list(ch) for ch in r.result.changes],
            'felt_readiness_impression': felt_fatigue,
            'active_recruited_center_count': len(visible_recruited),
            'active_contenders': [] if hidden else [list(c) for c in r.motion.contenders],
            'conscious_cover_deployed': decision.cover_mask is not None,
            'remembered_slices': remembered,
            'vitality_decompression_fired': r.ref in p.germ.vitality_routes,
            'tamim_reconciliation_quotient': p.tamim_quotient(),
            'held_open_contradiction_count': sum(
                1 for oc in p.germ.open_contradictions.values() if oc.disposition == 'HELD_OPEN_GERMINATING'
            ),
        }
        if set(packet) & cls.FORBIDDEN_LEAK_KEYS:
            raise AssertionError('SOROK_101_PACKET_LEAK')
        return packet

    @staticmethod
    def apply_retrospective_tip(
        p: ParticipantP3,
        tip_reply: dict,
        *,
        place: str,
        source_refs: tuple[int, ...],
        target_centers: tuple[int, ...],
    ) -> dict | None:
        """Layer (iii) & AD-05: INTERPRET_ONLY leaves ParticipantP3.state() 0-byte changed; REHEARSE proposes a witnessed sequence for the next opportunity."""
        disp = tip_reply.get('disposition', 'INTERPRET_ONLY')
        text = tip_reply.get('private_self_language')
        if disp == 'INTERPRET_ONLY' or text is None:
            return None
        if disp != 'REHEARSE':
            raise ValueError(f'INVALID_RETROSPECTIVE_DISPOSITION:{disp}')
        if not source_refs or not target_centers:
            raise ValueError('UNGROUNDED_REHEARSAL')
        words = tuple(str(w) for w in str(text).strip().split()[:12])
        if not words:
            return None
        available = p.packet_p3()
        bank = {s['ref']:tuple(s['marks']) for s in (available or {}).get('sources',())}
        if (p.self_closeted_centers().intersection(target_centers)
                or not all(i in bank for i in source_refs)
                or not all(k in p.germ.centers and set(source_refs).intersection(p.germ.centers[k].members)
                           for k in target_centers)
                or not any(words == bank[i] for i in source_refs)):
            raise ValueError('UNAVAILABLE_REHEARSAL')
        return dict(packet=digest(available), place=place, refs=list(source_refs),
                    centers=list(target_centers), words=list(words))


__all__ = [
    'Contract1FieldAbducer',
    'Contract2BatchContactCompiler',
    'Contract3WilliamsianTipProjector',
    'HANDOFFS',
    'InferenceProfile',
    'SparseSemanticBoundaryP3',
    'active_handoffs',
    'compile_wire',
    'expand_adult_history_decisions',
    'expand_checkpoint_principal_decisions',
    'expand_development_decisions',
    'parent_decision_instructions',
    'parent_response_abi',
]
