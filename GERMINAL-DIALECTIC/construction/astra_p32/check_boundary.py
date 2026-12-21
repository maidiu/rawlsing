import frozen_probes as f
def _need(ok, msg):
    if not ok: raise RuntimeError(msg)
def _contest():
    r = f.contest(); rows = r.get('contract2'); settle = r.get('settle')
    _need(isinstance(rows, list) and len(rows) == 2, 'contest: permutations')
    swaps, seen = [], []
    for row in rows:
        ids = tuple(row.get('ids') or ())
        _need(ids in (('a', 'z'), ('z', 'a')) and ids not in seen, 'contest: ids'); seen.append(ids)
        _need(row.get('selected') is None and row.get('chosen') is None, 'contest: tie resolved')
        swaps.append(dict(ids=list(ids), selected=None, chosen=None))
    _need(isinstance(settle, dict) and sorted(settle) == ['current', 'omitted', 'stale'], 'contest: attempts')
    rejected = {}
    for label in ('current', 'omitted', 'stale'):
        msg = settle[label]; _need(isinstance(msg, str) and msg, f'contest: {label} not rejected')
        rejected[label] = msg
    return dict(swaps=swaps, rejected=rejected)
def _adult():
    tree = f.ast.parse(f.Path(f.courts_p3.__file__).read_text())
    names = ('synth_plan', 'synth_constraints', 'synth_survey', 'synth_instrument')
    data = {n.targets[0].id: f.ast.literal_eval(n.value) for n in f.ast.walk(tree)
            if isinstance(n, f.ast.Assign) and isinstance(n.targets[0], f.ast.Name) and n.targets[0].id in names}
    _need(set(data) == set(names), 'adult: fixture literals')
    cues = {}
    for cue in ('concrete_kin_aunt', 'anonymous', 'concrete_kin_'):
        spec = f.deepcopy(data['synth_constraints'])
        c = spec['historically_supported_alternatives'][0]['material_practice_constraints'][0]; c['cue_terms'][0] = cue
        packet = dict(historical_organization_mode='BOUNDED_FICTIONAL_BACKFILL', issued_practice_constraints=f.issued_practice_alternatives(spec, 9600))
        try:
            plan = f.C1.validate_and_expand(packet, data['synth_plan'], data['synth_survey'])
        except ValueError as ex:
            _need(cue != 'concrete_kin_aunt', f'adult: clean cue rejected: {ex}'); cues[cue] = dict(valid=False, error=str(ex))
        else:
            _need(cue == 'concrete_kin_aunt' and isinstance(plan, dict) and 'endogenous_routine_bounds' in plan, f'adult: cue {cue} accepted')
            cues[cue] = dict(valid=True, bounds=plan['endogenous_routine_bounds'])
    compiler = f.sys.modules.get('dunya_ii_pass3.abduction_p3'); _need(compiler is not None, 'adult: compiler missing')
    survey = data['synth_survey']; marker = survey['mock_q_civic_voice']; plan = f.deepcopy(data['synth_plan'])
    plan['history']['formations'][1]['form']['id'] = marker
    try:
        actor, _ = compiler.compile_unified_adult_constitution('canary', 9600, plan, data['synth_constraints'], survey)
        pkt = compiler.build_participant_blind_interview_packet(actor, list(survey))
        roster = compiler.actor_evidence_roster(pkt); check = compiler.verify_zero_leak_blind_probe(actor, survey, data['synth_instrument'])
    except ValueError as ex:
        _need(str(ex) in ('BLIND_TARGET_VALUE','UNBLINDED_IDENTIFIER'), 'wrong rejection')
        canary = dict(blocked=True, error=f'{type(ex).__name__}: {ex}')
    else:
        pc, rc = marker in repr(pkt), marker in repr(roster); _need(not pc and not rc, 'adult: canary leaked')
        canary = dict(blocked=True, packet_contains=pc, roster_contains=rc, official=check)
    return dict(cues=cues, canary=canary)
def _mind():
    out = {}
    for disposition in ('INTERPRET_ONLY', 'REHEARSE'):
        p = f.ParticipantP3(); payload = dict(disposition=disposition, private_self_language='unwitnessed phrase', place='room', source_refs=(), target_centers=())
        try:
            receipt = f.C3.apply_retrospective_tip(p, payload,place='room',source_refs=(),target_centers=())
        except ValueError as ex:
            out[disposition] = dict(rejected=True, error=str(ex))
        else:
            out[disposition] = dict(rejected=False, receipts=len(p.log), made=receipt.result.made if receipt else None)
    interp, reh = out['INTERPRET_ONLY'], out['REHEARSE']
    _need(not interp['rejected'] and interp['receipts'] == 0 and not interp.get('made'), f'mind: interpretation not inert: {interp}')
    _need(reh['rejected'], f'mind: empty rehearsal accepted: {reh}')
    return out
def _portable():
    def one(eyes):
        with f.closing(f.cold(f.B)) as rt:
            def add(w, actors):
                w['portable_artifacts']['portable'] = dict(location='home', site='home', medium='linen', origin=0, length=24, users=[f.M], marks=['0', '4'], as_surface=True); return {}
            rt.window({f.M: 50}, visual={f.M: eyes}); rt._run('audit_add', f.M, {}, None, add)
            w, actor = rt.world(), rt.ledger.actor(f.M)[1]; room = rt.situation(w, actor); selected = rt.preview(f.M).selected
            products = list(getattr(room, 'products', ())); marks = [list(x.marks) for x in products]
            try:
                step, crash = rt.step(f.M)['status'], None
            except KeyError as ex:
                step, crash = None, repr(ex)
            return dict(access=f.Room.access(w, actor, 'portable'), product_marks=marks, local_marks=room.surfaces[0].matter if room.surfaces else (), selected=selected, step=step, crash=crash)
    shut, opened = one(False), one(True)
    _need(not any(shut['product_marks']), f'portable: marks visible shut: {shut}')
    _need(opened['crash'] is None and opened['step'] == 'PERFORMED', f'portable: opening crash: {opened}')
    return dict(shut=shut, open=opened)
def _social():
    with f.closing(f.cold(f.B)) as rt:
        w, actors = rt.world(), rt.ledger.actors(); ps = {aid: f.load_p3(a) for aid, a in actors.items()}; k, _ = f.exercise(ps[f.M])
        before = [actors[aid]['body']['nutrition'] for aid in (f.M, f.R)]; logs = len(ps[f.M].sharing_log)
        try:
            rt.encounter_planner.settle_scarce_sharing_solidarity(w, actors, ps, f.M, f.M, giver_center_id=k, shared_nutrition_delta=.05)
        except ValueError as ex:
            err = str(ex)
        else:
            raise RuntimeError('social: self-transfer accepted')
        after = [actors[aid]['body']['nutrition'] for aid in (f.M, f.R)]
        _need(after == before and len(ps[f.M].sharing_log) == logs, 'social: self-transfer mutated state')
        valid = rt.verify()['valid']; _need(valid, 'social: ledger invalid')
        return dict(error=err, before=before, after=after, sharing_records=len(ps[f.M].sharing_log), cold=valid)
def _period():
    out = {}
    try:
        row = f.period(1800, True, 1)
    except ValueError as ex:
        out['over'] = dict(refused=True, error=str(ex))
    else:
        _need(row.get('credited') == 0 and row.get('cold') is True, f'period: over budget: {row}')
        out['over'] = dict(refused=False, credited=row['credited'], meals=row['meals'], cold=row['cold'])
    free = 0
    for key, minutes, table, stock in (('over_none', 1800, False, 1), ('none', 0, False, 1)):
        try:
            row = f.period(minutes, table, stock)
        except ValueError as ex:
            _need(not table, f'period: unexpected refusal: {ex}'); out[key] = dict(refused=True, error=str(ex))
        else:
            _need(row.get('cold') is True and row.get('meals') == 0, f'period: absent table: {row}')
            _need(minutes != 1800 or row.get('credited') == 0, f'period: no-table over budget: {row}')
            out[key] = dict(refused=False, credited=row['credited'], meals=row['meals'], cold=row['cold'])
            if key == 'none': free = row.get('free', 0)
    safe = min(60, max(0, int(free) - 1))
    if safe > 0:
        row = f.period(safe, False, 1)
        _need(row.get('cold') is True and row.get('meals') == 0, f'period: absent table positive: {row}')
        out['none_positive'] = dict(minutes=safe, credited=row['credited'], meals=row['meals'], cold=row['cold'])
    return out
def run():
    return dict(contest=_contest(), adult=_adult(), mind=_mind(), portable=_portable(), social=_social(), period=_period())
