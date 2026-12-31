"""Run from construction with PYTHONPATH=.  Only temporary SQLite worlds are written."""
from copy import deepcopy
from dataclasses import asdict, replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from dunya_ii_pass3.runtime import initialize, DunyaPass3Runtime, load_p3, save_p3
from dunya_ii_pass3.semantic_p3 import Contract2BatchContactCompiler as C2
from dunya_ii_pass3.semantic_p3 import Contract3WilliamsianTipProjector as C3
from dunya_ii_pass3.controls import ast_noun_free_audit
from astra_engage_iii.types_p3 import PrivateTipAct, StrainVector, SituationP3, ProductSurface, OSSIFICATION_DU_MINUTES
from germ import View, Result, digest
from astra_engage_iii.germ_p3 import beloussov_hysteresis_gate


def require(ok, key):
    if not ok:
        raise AssertionError(key)


def frozen(p):
    return deepcopy((p.state(), asdict(p.somatic), p.trace.export()))


def refuse(p, reason, fn):
    before = frozen(p)
    try:
        fn()
    except ValueError as exc:
        require(str(exc) == reason, (reason, str(exc)))
    else:
        raise AssertionError('allowed ' + reason)
    require(before == frozen(p), 'non-atomic ' + reason)


def last(p, cid):
    return p.germ.centers[cid].exercise[-1]


def view(p, cid):
    return p.germ.history[last(p, cid)].view


def decide(p, *vs):
    return p.engage(SituationP3(tuple(vs)))


def projected(p, r, decision):
    before = frozen(p)
    pkt = C3.project_actor_tip_packet(p, r, p.somatic, decision)
    require(before == frozen(p), 'projection mutation')
    return pkt


def mediate(p, a, b, **kw):
    return p.mediate_constrained_sequence(a, b, place='z', sequence_words=('q',), **kw)


def horizon(p, a, b, peer):
    g = p.germ
    u, v = view(p, a), view(p, b)
    refs = last(p, a), last(p, b)
    kw = dict(prior_centers=(a, b), source_refs=refs, composed_words=('joined',))
    refuse(p, 'EXTRACTIVE_PSEUDO_SYNTHESIS_REJECTED',
           lambda: p.synthesize_horizon_center(u, **kw, metabolic_mode='INSULATING_EXTRACTIVE'))
    refuse(p, 'UNSUPPORTED_HORIZON_SPAN',
           lambda: p.synthesize_horizon_center(replace(u, sample=(0, 24) * 3), **kw))
    g.link_centers(a, b, 'VIOLATES', len(g.history), mass_minutes=900)
    mediate(p, a, b, hard_veto_present=True)
    g.link_centers(a, a, 'SUPPORTS', len(g.history), mass_minutes=1000)
    before = g.undiscounted_afterlife_load()
    h = p.synthesize_horizon_center(u, **kw)
    require(before > 0 and before == h.discharged_afterlife + g.undiscounted_afterlife_load(), 'load balance')
    require(h.dissolved_violates_edges and h.ref in p.prepare(u).motion.via, 'bounded horizon')
    require(h.ref not in p.prepare(v).motion.via, 'incompatible route')
    anchor = next(e for e in g.roots.values() if e.source_center == e.target_center == h.ref)
    p.sediment_period_p3('free', h.ref, h.ref, OSSIFICATION_DU_MINUTES)
    require(anchor.ossification_index == 0, 'unforced ossification')
    p.sediment_period_p3('bound', h.ref, h.ref, OSSIFICATION_DU_MINUTES, security_utility_coupling=.8)
    require(anchor.ossification_index > 0, 'absent ossification')
    mediate(p, a, b, hard_veto_present=True)
    mediate(p, h.ref, b, own_exercise_obstructed=True)
    start = g.undiscounted_afterlife_load()
    first = p.hold_open_contradiction('hidden-oc', a, b)
    require(first.disposition == 'HELD_OPEN_GERMINATING', 'hold')
    refuse(p, 'DUPLICATE_CONTRADICTION', lambda: p.hold_open_contradiction('hidden-oc', a, b))
    def mulch(i, tag):
        return p.mulch_held_contradiction('hidden-oc', i, domain_tag=tag, recast_words=('visible',))
    once, result = mulch(refs[0], 'hidden-A')
    for other in ('hidden-B', 'hidden-C'):
        again, result = mulch(refs[0], other)
        require(again == once and result is None and g.undiscounted_afterlife_load() == start, 'repeat discharge')
    twice, result = mulch(refs[1], 'hidden-B')
    require(result is None and twice.dissonance_load > 0, 'early recast')
    final, result = mulch(h.ref, 'hidden-C')
    require(not first.mulch_refs and not final.dissonance_load and result is not None, 'prefix or recast')
    require(h.ref in result.reindexed_cosmos_centers, 'missing cascade')
    require(start == result.discharged_afterlife + g.undiscounted_afterlife_load(), 'recast balance')
    pkt = projected(p, g.history[result.ref], decide(p, u))
    require('hidden-' not in json.dumps(pkt) and pkt['issued_tokens'] == ['visible'], 'oc disclosure')
    require(not mulch(h.ref, 'hidden-D')[1], 'double recast')
    return dict(ossification=anchor.ossification_index, discharged=result.discharged_afterlife)


def blocked(p, a, b, peer):
    p.hold_open_contradiction('id', a, b)
    for r in (1, 2):
        p.mulch_held_contradiction('id', r, domain_tag=str(r))
    p.germ.link_centers(a, b, 'SUBORDINATES_AS_CAPITAL', len(p.germ.history))
    refuse(p, 'CAPITAL_SUBORDINATION_BLOCKS_HORIZON_SYNTHESIS',
           lambda: p.mulch_held_contradiction('id', 3, domain_tag='3', recast_words=('q',)))
    return dict(refs=p.germ.open_contradictions['id'].mulch_refs)


def critical(p, a, b, peer):
    g = p.germ
    s = SituationP3((view(p, a), view(p, b)))
    edge = g.link_centers(a, a, 'SUPPORTS', len(g.history), mass_minutes=360, hysteretic_threshold=360)
    def evaluate(u):
        return p.ruh.classify_bifurcation_regime(g, p.engage(s).attempts, s, p.somatic, clinamen_u=u)
    require(not evaluate(0.).shi_critical_tipped and edge.active, 'tip without load')
    while g.undiscounted_afterlife_load() < 1.9 * edge.hysteretic_threshold:
        require(mediate(p, a, b, hard_veto_present=True).conserved_afterlife_delta > 0, 'veto')
    require(not evaluate(.999).shi_critical_tipped and edge.active, 'unstamped tip')
    require(evaluate(0.).shi_critical_tipped and not edge.active, 'missed tip')
    load = g.undiscounted_afterlife_load()
    refuse(p, 'INVALID_DISCHARGE_FRACTION', lambda: g.discharge_afterlife(targets=(a,), fraction=-.5))
    refuse(p, 'INVALID_DISCHARGE_FRACTION', lambda: g.discharge_afterlife(targets=(a,), fraction=1.1))
    require(g.discharge_afterlife(targets=(b,)) == 0 and g.undiscounted_afterlife_load() == load, 'remote discharge')
    drop = g.discharge_afterlife(targets=(a,), fraction=.5)
    require(drop > 0 and g.undiscounted_afterlife_load() + drop == load, 'partial balance')
    return dict(tipped=not edge.active, residual=load-drop)


def resolutions(p, a, b, peer):
    u, v = view(p, a), view(p, b)
    tie = SituationP3((u, replace(u, place='alternative')))
    before = deepcopy(p.state())
    d, bif, _ = p.resolve_crossroads(tie)
    require(d.selected is None and bif.regime == 'OPEN_UNRESOLVED_RIVALRY' and before == p.state(), 'unforced tie')
    s = SituationP3((u, v), products=(ProductSurface(u.place, ('x',), ('q',)),))
    d, bif, _ = p.resolve_crossroads(s, clinamen_u=.65)
    require(d.selected is not None, 'auxiliary resolution')
    p.settle(d.attempts[d.selected], Result(True, (0, 0, 0)), decision=d)
    p.germ.link_centers(a, b, 'VIOLATES', len(p.germ.history), mass_minutes=900)
    d, bif, h = p.resolve_crossroads(SituationP3((u, v)), horizon_words=('fresh',))
    require(bif.warrant_horizon_synthesis and h is not None, 'nested horizon')
    return dict(warrant=bif.regime, horizon=h.ref)


def proposed_mask(p, a, b, peer):
    v = view(p, b)
    p.germ.link_centers(b, a, 'SUPPORTS', len(p.germ.history))
    p.settle(p.prepare(v), Result(True, (0, 0, 0)))
    pkt = p.packet_p3(rehearsal_open=True)
    proposal = dict(packet=digest(pkt), take=[[s['ref'], 0, 1] for s in pkt['sources'][:2]])
    attempt = p.prepare(v, proposal)
    ma, mask = p.issue_with_mask(attempt, ('self_tip',))
    require(mask and not p.packet_p3(rehearsal_open=True), 'stale packet available')
    p.accrue_congealed_work('between', a, product_sig=('v',), effort_minutes=5)
    p.settle(ma, Result(True, (0, 0, 0)))
    bad = {}
    save_p3(bad, p)
    op = bad['dunya_participant']['operations'][-1]
    op['proposal'] = None
    refuse(p, 'UNREPRODUCIBLE_ACT', lambda: load_p3(bad))
    return dict(masked=True, refused_tamper=True)


def tipped_choice(p, a, b, peer):
    s = SituationP3((view(p, a), view(p, b)))
    edge = p.germ.link_centers(a, a, 'SUPPORTS', len(p.germ.history), mass_minutes=360, hysteretic_threshold=360)
    while p.germ.undiscounted_afterlife_load() < 1.9 * edge.hysteretic_threshold:
        require(mediate(p, a, b, hard_veto_present=True).conserved_afterlife_delta > 0, 'veto')
    d, bif, _ = p.resolve_crossroads(s, clinamen_u=0.)
    require(bif.shi_critical_tipped and d.selected and not edge.active, 'tipped selection')
    p.settle(d.attempts[d.selected], Result(True, (0, 0, 0)), decision=d)
    bad = {}
    save_p3(bad, p)
    bad['dunya_participant']['operations'][-1]['resolution'] = 'wrong'
    refuse(p, 'UNREPRODUCIBLE_RESOLUTION', lambda: load_p3(bad))
    return dict(regime=bif.regime, refused_tamper=True)


def masks(p, a, b, peer):
    g = p.germ
    v, u = view(p, b), view(p, a)
    decision = decide(p, v)
    original = g.history[last(p, b)]
    clear = projected(p, original, decision)
    require(clear['issued_tokens'] == list(original.issued) and original.issued, 'clear surface')
    attempt = p.prepare(v)
    initial = g.undiscounted_afterlife_load(), p.somatic.allostatic_wear
    masked, mask = p.issue_with_mask(attempt, ('self_tip',), mask_source_center=b)
    require(mask.self_directed and masked.words != attempt.words and b in p.self_closeted_centers(), 'mask bypass')
    p.accrue_congealed_work('interposed', a, product_sig=('a',), effort_minutes=15)
    r = p.settle(masked, Result(True, (0, 0, 0)))
    packet = projected(p, r, decision)
    require(not packet['active_contenders'] and not packet['remembered_slices'], 'contender disclosure')
    require(packet['issued_tokens'] == list(mask.public_words), 'missing public cover')
    require(not projected(p, original, decision)['issued_tokens'], 'historical disclosure')
    require(not p.packet_p3(rehearsal_open=True) and not p.packet(), 'fallback disclosure')
    require(g.undiscounted_afterlife_load() == initial[0] and p.somatic.allostatic_wear > initial[1], 'mask conservation')
    oc = p.hold_open_contradiction('sealed', a, b, internal_sanction_threat=1.)
    require(oc.disposition == 'SELF_CLOSETED_MASKED' and g.undiscounted_afterlife_load() > 0, 'self hold')
    act = PrivateTipAct('SYMBOLIC_SYNTHESIS', 'x', (), (original.ref,), original.issued, (b,))
    refuse(p, 'UNAVAILABLE_PRIVATE_SOURCE', lambda: p.reenter_private_tip(act, StrainVector()))
    refuse(p, 'UNAVAILABLE_REHEARSAL', lambda: C3.apply_retrospective_tip(
        p, dict(disposition='REHEARSE', private_self_language=' '.join(original.issued)),
        place='x', source_refs=(original.ref,), target_centers=(b,)))
    v2 = p.prepare(u)
    m2, cover = p.issue_with_mask(v2, ('self_tip',), mask_source_center=b)
    require(cover.mask_source_center is None and m2.words != original.issued, 'hidden cover source')
    return dict(load=g.undiscounted_afterlife_load(), wear=p.somatic.allostatic_wear)


def contract(p, a, b, peer):
    v = View((0, 2, 0, 2), (0, 1, 2, 3), ('m',), 's', matter=('q',), handles=('q',))
    h = p.synthesize_horizon_center(v, prior_centers=(a, b), source_refs=(last(p, a), last(p, b)), composed_words=('q',))
    branches = [dict(branch_id=f'unblinded-{i}', site=f's{i}', milieu_cues=['m'], matter_tokens=['q']) for i in range(2)]
    event = dict(circumstances=dict(candidate_branches=branches))
    dirty = deepcopy(event)
    dirty['circumstances']['candidate_branches'][0]['milieu_cues'].append(dict(branch_id='unblinded-0'))
    refuse(p, 'INVALID_SURFACE_TOKENS', lambda: C2.resolve_branch_via_participant(p, dirty))
    _, d, _ = C2.resolve_branch_via_participant(p, event)
    require(d.selected is None, 'unforced selection')
    renamed = deepcopy(event)
    renamed['circumstances']['candidate_branches'][0]['branch_id'] = 'renamed'
    require(C2.resolve_branch_via_participant(p, renamed)[1] == d, 'identifier dependence')
    attempt = next(iter(d.attempts.values()))
    require(h.ref in attempt.motion.via, 'contact did not recruit horizon')
    ma, mask = p.issue_with_mask(attempt, ('self_tip',), self_directed=True)
    r = p.settle(ma, Result(True, (0, 0, 0)))
    packet = projected(p, r, d)
    require('unblinded-' not in json.dumps(packet) and packet['active_recruited_center_count'] == 0, 'branch leakage')
    return dict(visible=packet['issued_tokens'])


def edges(p, a, b, peer):
    g = p.germ
    edge = g.link_centers(a, b, 'SUPPORTS', len(g.history), mass_minutes=720)
    before = frozen(p)
    require(beloussov_hysteresis_gate(deepcopy(edge), 690, clinamen_u=0.), 'detached gate')
    require(edge.active and frozen(p) == before, 'detached probe tainted owner')
    require(not beloussov_hysteresis_gate(edge, 640, clinamen_u=0.) and edge.active, 'below band')
    require(beloussov_hysteresis_gate(edge, 50, clinamen_u=0.) and not edge.active, 'live gate')
    require(not beloussov_hysteresis_gate(edge, 720) and not edge.active, 'direction')
    require(beloussov_hysteresis_gate(edge, 720, restoring=True) and edge.active, 'restoration')
    period = p.sediment_period_p3('p', a, last(p, a), OSSIFICATION_DU_MINUTES, security_utility_coupling=.6)
    require(edge.ossification_index > 0, 'period not applied')
    refuse(p, 'PERIOD_INPUT_REQUIRED', lambda: g.accrue_sediment_ossification(edge, period))
    refuse(p, 'SYNTHESIS_INPUT_REQUIRED', lambda: g.mint_horizon_center(
        g.history[len(g.history)], (a,b), (last(p,a),last(p,b))))
    return dict(ossification=edge.ossification_index, active=edge.active)


def visible(p, a, b, peer):
    orig = p.germ.history[last(p, b)]
    act = PrivateTipAct('SYMBOLIC_SYNTHESIS', 'x', (), (orig.ref,), orig.issued, (b,))
    mediate(p, b, a, own_exercise_obstructed=True)
    before = p.germ.undiscounted_afterlife_load()
    p.reenter_private_tip(act, StrainVector())
    require(p.germ.undiscounted_afterlife_load() < before, 'grounded tip blocked')
    u = view(p, a)
    ma, m = p.issue_with_mask(p.prepare(orig.view), ('self_tip',), mask_source_center=a)
    r = p.settle(ma, Result(True, (0, 0, 0)))
    require(projected(p, r, decide(p, orig.view))['issued_tokens'] == list(m.public_words), 'cover lost')
    p.settle(p.prepare(u), Result(True, (0, 0, 0)))
    pkt = p.packet_p3(rehearsal_open=True)
    require(pkt and pkt['sources'] and not p.self_closeted_refs().intersection(s['ref'] for s in pkt['sources']), 'visible/hidden mix')
    return dict(accessible=len(pkt['sources']))


def work(p, a, b, peer):
    g = p.germ
    key = 'local'
    def accrue():
        return p.accrue_congealed_work(key, a, product_sig=('prod',), effort_minutes=240, co_producers=(peer,))
    first = accrue()
    second = accrue()
    require(first.invested_effort_minutes == 240 and second.invested_effort_minutes == 480, 'work prefix')
    def take(**kw):
        return p.apprehend_work_appropriation(key, appropriator_id=peer, **kw)
    gift = take(consented_gift=True)
    require(not gift['protective_violates_minted'] and not g.work_bonds[key].expropriated, 'gift')
    require(take(banner_capture=True)['protective_violates_minted'], 'unrecognized capture')
    require(take()['protective_violates_minted'] and g.work_bonds[key].expropriated and not second.expropriated, 'appropriation')
    def scaffold(minutes, varied=False, mode='CIRCULATORY'):
        return p.settle_scaffolded_co_achievement(a, peer, place='s', scaffold_words=('v',),
            effort_minutes=minutes, learner_varied_method=varied, metabolic_mode=mode)
    for minutes, varied in ((0, False), (1, True)):
        refuse(p, 'INVALID_CONGEALED_WORK_PARAMETERS', lambda: scaffold(minutes, varied))
    outcomes = [scaffold(180).outcome, scaffold(180, True).outcome, scaffold(180, True, 'INSULATING_EXTRACTIVE').outcome]
    require(len(set(outcomes)) == 3, 'scaffold branches')
    before = g.undiscounted_afterlife_load()
    veto = mediate(p, a, b, hard_veto_present=True)
    watch = mediate(p, a, b, watcher_gate_present=True)
    effort = mediate(p, a, b, own_exercise_obstructed=True)
    free = mediate(p, a, b)
    require([x.fluency_bonus_after for x in (veto, watch, effort, free)] == [0, 0, 1, 2], 'fluency')
    require(not g.history[effort.ref].result.made and g.history[free.ref].result.made, 'local outcome')
    require(g.undiscounted_afterlife_load() == before + sum(x.conserved_afterlife_delta for x in (veto, watch, effort, free)), 'mediation balance')
    return dict(fluency=free.fluency_bonus_after, scaffolds=len(outcomes))


def exercise(probe, folder):
    path = Path(folder) / (probe.__name__ + '.sqlite')
    rt = initialize(path)
    try:
        actors = rt.ledger.actors()
        owner = next(k for k, row in actors.items() if len(load_p3(row).germ.centers) >= 2)
        peer = next(k for k in actors if k != owner)
        def peers(rows):
            return {k: v for k, v in rows.items() if k != owner}
        original = deepcopy(actors[owner])
        world = deepcopy(rt.world())
        old = original['dunya_participant']
        prefix = frozen(load_p3(original))
        require(old['format'] == 2, 'format')
        expected = {}
        def operation(w, rows):
            p = load_p3(rows[owner])
            a, b = tuple(p.germ.centers)[:2]
            result = probe(p, a, b, peer)
            require(rows == actors and w == world, 'direct world or peer mutation')
            save_p3(rows[owner], p)
            expected['state'] = frozen(p)
            expected['result'] = result
            return dict(probe=probe.__name__)
        rt._run('local_audit', owner, {}, probe.__name__, operation)
        require(rt.verify()['valid'], 'hot chain')
    finally:
        rt.close()
    for i in range(2):
        rt = DunyaPass3Runtime(path)
        try:
            require(rt.verify()['valid'], 'cold chain')
            rows = rt.ledger.actors()
            require(rt.world() == world and peers(rows) == peers(actors), 'world or peer drift')
            current = rows[owner]['dunya_participant']
            n = len(old['operations'])
            require(current['operations'][:n] == old['operations'] and current['legacy'] == old['legacy'], 'frozen rows')
            require(frozen(load_p3(original)) == prefix, 'frozen participant')
            require(frozen(rt.person(owner)) == expected['state'], (probe.__name__, i, 'state'))
            saved = {}
            save_p3(saved, rt.person(owner))
            require(saved['dunya_participant'] == current, 'resave')
            if i == 0:
                frozen_first = deepcopy(current)
                def resume(w, actors):
                    participant = load_p3(actors[owner])
                    participant.accrue_congealed_work('continuation', a_id, product_sig=('resume',), effort_minutes=1)
                    save_p3(actors[owner], participant)
                    expected['state'] = frozen(participant)
                    return dict(probe='continuation')
                a_id = next(iter(rt.person(owner).germ.centers))
                rt._run('local_resume', owner, {}, probe.__name__ + '_resume', resume)
            else:
                require(current['operations'][:-1] == frozen_first['operations'], 'second prefix taint')
                require(frozen_first['check'] == load_p3({'dunya_participant': frozen_first}).trace.export()['check'], 'first cold state')
            bad = deepcopy(rows[owner])
            bad['dunya_participant']['operations'] = current['operations'][:n]
            try:
                load_p3(bad)
            except ValueError as exc:
                require(str(exc) == 'COLD_PARTICIPANT_MISMATCH', 'tamper guard')
            else:
                raise AssertionError('missing suffix accepted')
        finally:
            rt.close()
    return dict(state=current['check'], first_cold=frozen_first['check'], journal=digest(current['operations']),
                prefix=digest(old), suffix_ops=len(current['operations']) - n,
                result=expected['result'], cold_reopens=2, world_peer_drift=False)


if __name__ == '__main__':
    checks = ast_noun_free_audit()
    require(all(checks[k] for k in ('zero_forbidden_imports', 'pure_algebraic_membrane_verified',
                                     'zero_crusty_forms_monoliths_imported')), 'noun audit')
    with TemporaryDirectory() as folder:
        report = {probe.__name__: exercise(probe, folder)
                  for probe in (horizon, blocked, critical, resolutions, tipped_choice, proposed_mask, masks, contract, edges, visible, work)}
    print(json.dumps(dict(status='PASS', noun_free=True, probes=report), sort_keys=True, separators=(',', ':')))
