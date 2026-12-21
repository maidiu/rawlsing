"""Astra independent falsifiers. Pass the frozen checkout and extracted lives_pass3."""
import ast
from pathlib import Path
from copy import deepcopy
from dataclasses import replace
from contextlib import closing
from collections import Counter
import sqlite3,sys,json,hashlib
C = Path(sys.argv[1]).resolve() / 'GERMINAL-DIALECTIC' / 'construction'
L = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(C))
from dunya_ii_pass3.controls import need, pins, pass3_files
from dunya_ii_pass3.runtime import DunyaPass3Runtime, save_p3,load_p3, occasion_p3,View,Result,digest
from dunya_ii_pass3.courts_p3 import _seed_center_with_openings
from dunya_ii_pass3.semantic_p3 import Contract1FieldAbducer as C1,Contract2BatchContactCompiler as C2,Contract3WilliamsianTipProjector as C3
from dunya_ii_pass3.room import SituationBuilderP3 as Room, episode_p3
from dunya_ii_pass3.schedules_p3 import settle_compressed_period_p3 as compress
from astra_engage_iii import ParticipantP3,SituationP3,StrainVector
from fixture import view
M,R='Mariam','Rima'
def cold(stem):
    db=Path(L,stem+'.sqlite').resolve()
    rt=DunyaPass3Runtime(':memory:')
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)) as src:
        src.backup(rt.ledger.conn)
    return rt

from astra_engage_iii import (PrivateTipAct, beloussov_hysteresis_gate, apprehend_features,
                              falsification_aperture_brake, compute_aperture)
from dunya_ii_pass3.runtime import IndependentWorldAuthority
from dunya_ii_pass3.abduction_p3 import issued_practice_alternatives
from dunya_ii_pass3 import courts_p3

B = 'b2f-encounter'
D = 'compressed-21d-p3'


def reopen(rt):
    copy = DunyaPass3Runtime(':memory:')
    rt.ledger.conn.backup(copy.ledger.conn)
    return copy


def exercise(p):
    return next((k, c.exercise[-1]) for k, c in p.germ.centers.items() if c.exercise)


def second_open(kind):
    # Deliberately expose the public component to the same commit boundary used by step.
    with closing(cold(B)) as rt:
        need(rt.verify()['valid'], B)

        def apply(w, actors):
            ps = {aid: load_p3(actors[aid]) for aid in (M, R)}
            p = ps[M]
            k, ref = exercise(p)
            if kind in ('root', 'normalization'):
                e = p.germ.link_centers(k, k, 'SUPPORTS', ref, mass_minutes=900)
                if kind == 'normalization':
                    p.step_power_field_normalization(e.edge_id, engulfment=.55,
                        material_cushion=.4, vulgar_cue_overlap=.2)
            elif kind == 'gravity':
                p.step_material_reputational_gravity(k, latent_root_strength=.6,
                                                     base_provisioning_gravity=.9)
            elif kind == 'sharing':
                rt.encounter_planner.settle_scarce_sharing_solidarity(
                    w, actors, ps, M, R, giver_center_id=k, shared_nutrition_delta=.05)
            else:
                raise ValueError(kind)
            for aid in ps:
                save_p3(actors[aid], ps[aid])
            return dict(live_state=digest(p.state()))

        result = rt._run('audit_' + kind, M, {}, None, apply)
        with closing(reopen(rt)) as other:
            valid = other.ledger.verify_chain()['valid']
            try:
                other.verify()
                status = 'exact' if digest(other.person(M).state()) == result['live_state'] else 'different'
            except ValueError as exc:
                status = str(exc)
        return dict(chain_valid=valid, reopen=status)


def hidden():
    # A nonzero transient strain, never sufficient to make a new gate.
    with closing(cold(B)) as rt:
        p = rt.person(M)
    other = deepcopy(p)
    sv = StrainVector(moral_betrayal=(0, 9, 7))
    for i in range(5):
        v = view('hall', 'room', pulse=('hem', 'stitch'), milieu=('seminar',))
        for who, strain in ((p, sv), (other, None)):
            who.settle(who.prepare(v), Result(True, sv.total_triple), strain_vec=strain)
    a = {}
    save_p3(a, p)
    q = load_p3(json.loads(json.dumps(a)))
    candidates = apprehend_features(('x', 'y', 'z'), ('x', 'y', 'q', 'x', 'y', 'r'), aperture=1.6)
    def test(person):
        g = person.germ
        mass = g.falsification_mass()
        mode, matches = falsification_aperture_brake(g, candidates, anomie_opacity=.8, receiver_crisis=.8)
        width = compute_aperture(person.somatic, threat_salience=.8, falsification_mass=mass)
        boundary = apprehend_features(('a','b','c','d'), ('a','b','c','e','f'), aperture=width)
        return dict(new_readings=len(boundary),state=digest(person.state()), strains=len(g.strain_records), mass=mass,
                    aperture=width,
                    brake=mode, kept=len(matches))
    return dict(live=test(p), cold=test(q), without_vector=test(other))


def contest():
    p = ParticipantP3()
    _seed_center_with_openings(p, 'forum', ('seminar',), ('alpha', 'stand'), ('beta', 'hold'))
    vs = tuple(view('hall', place, handles=(handle,), milieu=('seminar',))
               for place, handle in [('forum','forum_h1'), ('second','forum_h3')])
    room = SituationP3(vs)
    current = p.engage(room)
    old = p.engage(SituationP3(vs[:1]))
    a = current.attempts['forum']
    need(old.selected == 'forum' and current.selected is None and a.words, 'bad rivalry setup')
    results = {}
    for label, dec in [('current', current), ('omitted', None), ('stale', old)]:
        q = deepcopy(p)
        try:
            r = q.settle(a, Result(True, (0,0,0)), episode=episode_p3(room, False), decision=dec)
        except ValueError as ex:
            results[label] = str(ex)
            continue
        actor = {}
        save_p3(actor, q)
        try:
            replay = load_p3(json.loads(json.dumps(actor)))
            status = digest(replay.state()) == digest(q.state())
        except ValueError as ex:
            status = str(ex)
        results[label] = dict(issued=r.issued, replay=status)
    swaps = []
    for ids in [('a','z'), ('z','a')]:
        branches = [dict(branch_id=i, site='table', handles=v.handles, milieu_cues=v.milieu,
                         x=v.x, y=v.y) for i,v in zip(ids,vs)]
        row = dict(circumstances=dict(candidate_branches=branches))
        accepted = C2.validate_prospective_batch(dict(prospective=[row]*3, retrospective=None))
        chosen, dec, _ = C2.resolve_branch_via_participant(p, accepted[0])
        swaps.append(dict(ids=ids, selected=dec.selected, grounds=dec.grounds,
                          warrant=dec.warrant_packet, chosen=chosen['handles'] if chosen else None))
    return dict(grounds=current.grounds, choices=[x.words for x in current.attempts.values()],
                settle=results, contract2=swaps)


def period(minutes, table, stock):
    with closing(cold(D)) as rt:
        rt.window({M:0}, machine=0, supply=stock)
        if not table:
            def take(w, actors):
                w['meal_tables'].pop(w['positions'][M])
                return {}
            rt._run('audit_remove_table', M, {}, None, take)
        w = rt.world()
        available = rt.preview(M).selected
        row = compress(rt, M, 'tomorrow', 1, practice_minutes_total=minutes)
        with closing(reopen(rt)) as q:
            return dict(table=table, preview=available, food=w['sites']['home']['food'],
                        free=w['dunya_household']['free_minutes'][M],
                        machine=w['dunya_household']['machine_minutes'],
                        requested=minutes, credited=row['sedimented_minutes'],
                        meals=row['realized_meals'], nutrition=q.ledger.actor(M)[1]['body']['nutrition'],
                        cold=q.verify()['valid'])


def social():
    with closing(cold(B)) as rt:
        w, actors = rt.world(), rt.ledger.actors()
        ps = {aid:load_p3(a) for aid,a in actors.items()}
        k, _ = exercise(ps[M])
        def reserves():
            return [actors[aid]['body']['nutrition'] for aid in (M,R)]
        before = reserves()
        rt.encounter_planner.settle_scarce_sharing_solidarity(
            w, actors, ps, M, M, giver_center_id=k, shared_nutrition_delta=.05)
        after = reserves()
        calls = []
        def track(*args, **kwargs):
            action = rt.encounter_planner.plan_coactor(*args, **kwargs)
            calls.append(action.action)
            return action
        rt.world_authority = IndependentWorldAuthority(track)
        care = occasion_p3(rt, M, 'CARE', recipient=R, allow_partner=True)
        return dict(before=before, self_share=after, self_sharing_records=len(ps[M].sharing_log),
                    care=care['status'], coactor_actions=calls, cold=rt.verify()['valid'])


def mind():
    p = ParticipantP3()
    def apply(disposition):
        receipt = C3.apply_retrospective_tip(p, dict(disposition=disposition,
            private_self_language='unwitnessed phrase'), place='room', source_refs=(), target_centers=())
        return dict(receipts=len(p.log), made=receipt.result.made if receipt else None)
    return {name:apply(name) for name in ('INTERPRET_ONLY', 'REHEARSE')}


def adult():
    # Reuse only input literals from the exact BM-5 fixture.
    tree = ast.parse(Path(courts_p3.__file__).read_text())
    data = {n.targets[0].id:ast.literal_eval(n.value) for n in ast.walk(tree)
            if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)
            and n.targets[0].id in ('synth_plan','synth_constraints','synth_survey','synth_instrument')}
    results = {}
    for cue in ('concrete_kin_aunt','anonymous','concrete_kin_'):
        spec = deepcopy(data['synth_constraints'])
        c = spec['historically_supported_alternatives'][0]['material_practice_constraints'][0]
        c['cue_terms'][0] = cue
        packet = dict(historical_organization_mode='BOUNDED_FICTIONAL_BACKFILL',
                      issued_practice_constraints=issued_practice_alternatives(spec,9600))
        try:
            plan = C1.validate_and_expand(packet,data['synth_plan'],data['synth_survey'])
            results[cue] = plan['endogenous_routine_bounds']
        except ValueError as ex:
            results[cue] = str(ex)
    from dunya_ii_pass3 import abduction_p3 as compiler
    survey = data['synth_survey']
    marker = survey['mock_q_civic_voice']
    for label in ('plain','canary'):
        plan = deepcopy(data['synth_plan'])
        if label == 'canary':
            plan['history']['formations'][1]['form']['id'] = marker
        actor, _ = compiler.compile_unified_adult_constitution(
            'canary', 9600, plan, data['synth_constraints'], survey)
        pkt = compiler.build_participant_blind_interview_packet(actor, list(survey))
        roster = compiler.actor_evidence_roster(pkt)
        check = compiler.verify_zero_leak_blind_probe(actor, survey, data['synth_instrument'])
        results[label] = dict(marker=marker, packet_contains=marker in repr(pkt),
                              roster_contains=marker in repr(roster), official=check)
    return results


def portable(eyes):
    with closing(cold(B)) as rt:
        def add(w, actors):
            w['portable_artifacts']['portable'] = dict(location='home',site='home', medium='linen',
                origin=0, length=24, users=[M], marks=['0','4'], as_surface=True)
            return {}
        rt.window({M:50}, visual={M:eyes})
        rt._run('audit_add', M, {}, None, add)
        w, actor = rt.world(), rt.ledger.actor(M)[1]
        room = rt.situation(w, actor)
        d = rt.preview(M)
        try:
            result = rt.step(M)['status']
        except KeyError as exc:
            result = repr(exc)
        return dict(access=Room.access(w,actor,'portable'), product_marks=room.products[0].marks,
                    local_marks=room.surfaces[0].matter, selected=d.selected, step=result)


def friction():
    with closing(cold(B)) as rt:
        p = rt.person(M)
        w, actor = rt.world(), rt.ledger.actor(M)[1]
    (a, b) = sorted(p.germ.centers)
    source = p.germ.centers[a].exercise[-1]
    edge = p.germ.link_centers(a,a,'SUPPORTS',source,mass_minutes=900)
    states = [edge.active]
    for _ in range(2):
        beloussov_hysteresis_gate(edge,0,acute_shock=.80)
        states.append(edge.active)
    def narrow(breadth):
        q = deepcopy(p)
        s = q.step_power_field_normalization(edge.edge_id,engulfment=0.,
            material_cushion=0.,vulgar_cue_overlap=0.,centrality_gain_rate=1e-8,access_breadth=breadth)
        return dict(breadth=breadth,posture=s.posture,active=q.germ.roots[edge.edge_id].active)
    def projection(sync):
        w['communal_synchrony'] = {w['positions'][M]:sync}
        q = deepcopy(p)
        q.somatic.co_subjectivity[R] = .8
        return Room.observe_projection(w, actor, q, R, ('unencountered-noise',))
    def frame(cid):
        return p.apprehend_referent_frame(cid,referent_id='unencountered',
            referent_group_cues=('unknown',),insulating_cushion=.95,
            peer_abstracting_utterance=True)['activated_layer']
    def load(words):
        q = deepcopy(p)
        att = q.prepare(p.germ.history[source].view)
        need(att.motion.via[0] == a,'same root')
        # Algebraic sensitivity only. Hold the motion fixed and vary issued length.
        return q.germ.conserve_defeated_contenders(len(q.log),None,{
            att.view.place:replace(att,words=('0',)*words)})[0].residual_load
    return dict(repeated_shock=states, narrow=[narrow(.079),narrow(.080)],
                unconnected_start=b, propagated=p.germ.propagate_cross_place_orientation(
                    len(p.log), (b,), threat_salience=.60),
                rooted=a, unknown_at_root=frame(a), unknown_elsewhere=frame(b),
                low_sync=projection(.64), high_sync=projection(.65),
                one_token=load(1), twenty_tokens=load(20))


def unrelated():
    with closing(cold(B)) as rt:
        p = rt.person(M)
    a, b = sorted(p.germ.centers)
    need(not p.germ.roots and not p.germ.afterlife,'unexpected prior roots or residues')
    def load(q):
        return q.germ.undiscounted_afterlife_load()
    def rupture(q):
        return q.step_material_reputational_gravity(b, latent_root_strength=.6,
            base_provisioning_gravity=.27).outcome
    control = rupture(deepcopy(p))
    for _ in range(2):
        p.step_material_reputational_gravity(a,latent_root_strength=.9,base_provisioning_gravity=.8)
    before = load(p)
    q = deepcopy(p)
    ref = p.germ.centers[b].exercise[-1]
    q.reenter_private_tip(PrivateTipAct('SYMBOLIC_SYNTHESIS','room',(),(ref,),('new',),(b,)),StrainVector())
    return dict(stored_at=a, targeted=b, before=before, after_unrelated_synthesis=load(q),
                baseline=control, driven=rupture(p), after_unrelated_rupture=load(p))


def scope():
    # Syntactic direct calls only. Report exceptions in the code review.
    wanted = """step_power_field_normalization step_material_reputational_gravity
        step_normalization_drift evaluate_material_reputational_gravity beloussov_hysteresis_gate
        falsification_aperture_brake observe_projection settle_scarce_sharing_solidarity
        apprehend_referent_frame couple_field_via_bond apply_mask_and_rumination_tax
        apply_reproduction_slack_tax issue_with_mask step_layer3_and_layer5_dissociation
        apply_retrospective_tip project_actor_tip_packet validate_prospective_batch validate_and_expand
        resolve_branch_via_participant compute_endogenous_routine_share dispatch_if_warranted
        reenter_private_tip settle_cookout_shelter reactivate_subordinated_exclusion classify_metabolic_direction
        apprehend_features conserve_defeated_contenders settle_strain_dynamics""".split()
    hits = {k:[] for k in wanted}
    for name in ('astra_engage_iii','dunya_ii_pass3'):
        for path in sorted((C/name).glob('*.py')):
            if path.stem in ('controls','courts_p3','verify','release'):
                continue
            for node in ast.walk(ast.parse(path.read_text())):
                if not isinstance(node, ast.Call):
                    continue
                fn = getattr(node.func,'attr',getattr(node.func,'id',None))
                if fn in hits:
                    hits[fn].append(f'{path.name}:{node.lineno}')
    return hits


def continue_all():
    rows = {}
    for f in sorted(L.glob('*.sqlite')):
        with closing(cold(f.stem)) as rt:
            original = rt.verify()
            actor = sorted(rt.ledger.actors())[0]
            initial = len(rt.person(actor).log)
            operations = Counter(e['envelope']['payload'].get('operation','-') for e in rt.ledger.events())
            step = rt.step(actor)
            with closing(reopen(rt)) as other:
                rows[f.stem] = dict(actor=actor, valid=original['valid'], events=original['events'], operations=dict(operations),
                     head=original['last_hash'], step=step['status'], selected=step['selected'],
                     delta=len(other.person(actor).log)-initial, verified_after=other.verify()['valid'])
    need(len(rows)==9 and all(x['valid'] and x['verified_after'] for x in rows.values()),'cold ledger')
    return rows


def alternatives():
    # Same supplied locks as SURG-U9. Add one available, open route of that very Center.
    from germ import Gate
    p = ParticipantP3()
    k, ref = _seed_center_with_openings(p, 'closed_room', ('foreclosed',), ('try_open','knock'))
    for relation in ('SUPPORTS','VIOLATES'):
        p.germ.link_centers(k,k,relation,ref,mass_minutes=900)
    c = p.germ.centers[k]
    c.gates.append(Gate(ref,('foreclosed',)))
    p.germ.strain_records[ref] = StrainVector(status_humiliation=(40,85,82))
    p.somatic.lethal_harm_gate_floor = .22
    shut = View((), (), ('foreclosed',), 'closed_room')
    usable = view('hall','open',pulse=('try_open','knock'),milieu=('available',))
    def assess(*surfaces):
        d = p.engage(SituationP3(surfaces))
        return dict(mode=d.existential_mode, selected=d.selected,
                    via={key:att.motion.via for key,att in d.attempts.items()},
                    words={key:att.words for key,att in d.attempts.items()})
    modes = dict(shut=assess(shut), usable=assess(usable), together=assess(shut,usable))
    c.exclusions.append((ref,('foreclosed',),('try_open','knock')))
    changed = p.germ.reactivate_subordinated_exclusion(k,('try_open','knock'),ref+100)
    return dict(modes=modes, missing_witness=ref+100 not in p.germ.history, reactivated=changed)


def mask():
    with closing(cold(B)) as rt:
        p = rt.person(M)
    a,b = sorted(p.germ.centers)
    original = p.prepare(p.germ.history[p.germ.centers[a].exercise[-1]].view)
    before = p.somatic.vigilance_wm
    public, _ = p.issue_with_mask(original, ('watched',), mask_source_center=b)
    row = dict(private=original.words, issued=public.words, wm=[before,p.somatic.vigilance_wm])
    try:
        row['stage'] = 'settle'
        p.settle(public,Result(True,(0,0,0)))
        actor = {}
        save_p3(actor,p)
        row['stage'] = 'reopen'
        load_p3(json.loads(json.dumps(actor)))
        row['reopen']='exact'
    except ValueError as ex:
        row['failure']=str(ex)
    return row


if __name__ == '__main__':
    pins()
    bank = C/'dunya_ii_pass3'/'evidence.json'
    need(hashlib.sha256(bank.read_bytes()).hexdigest() ==
         'd485715720f3bceb06ea121ba1fbdc1bb2d5d36a2cff01038aafeb30db778c1b', 'Pass 3.1 evidence')
    need(pass3_files()==json.loads(bank.read_text())['sources'],'release drift')
    for line in (L/'SHA256SUMS').read_text().splitlines():
        sha,name = line.split('  ',1)
        need(hashlib.sha256((L/name).read_bytes()).hexdigest()==sha,name)
    report = dict(ledgers=continue_all(),
        second_open={k:second_open(k) for k in ('root','normalization','gravity','sharing')},
        hidden=hidden(), contest=contest(), mask=mask(), alternatives=alternatives(),
        contract1=adult(), contract3=mind(),
        material=[period(0,True,1),period(1800,True,1),period(1800,False,1),period(1800,False,0)],
        portable=[portable(False),portable(True)], social=social(),
        friction=friction(), unrelated=unrelated(), direct_calls=scope())
    print(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False))
