"""Priority, decisive exercise pairs, sourced orientations and reversible checks."""
from copy import deepcopy
from dataclasses import asdict, replace
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
NUCLEUS_DIR = HERE.parent / 'astra_nucleus'
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import nucleus
import surfaces
if str(NUCLEUS_DIR) not in sys.path:
    sys.path.insert(0, str(NUCLEUS_DIR))
import life
import household
import support
from germ import Motion, Receipt, Result
from person import digest
from support import need, cut, replays

M, R, PAGE, ROOM = life.M, life.R, life.PAGE, life.ROOM
CUE = ('bell',)


def _json(value):
    return json.loads(json.dumps(value, ensure_ascii=False, allow_nan=False))


def _fresh(world):
    world.window()
    if 'same' in world.surfaces:
        key = str(len(world.events))
        while key in world.surfaces:
            key += '_'
        world.surfaces[key] = world.surfaces.pop('same')
    return world.lay('same', PAGE, 16, 48)


def _view(world):
    return world.surfaces['same'].view('same', ROOM + CUE, False, True, True)


def _capabilities(world, view):
    p = world.people[M]
    g = p.germ
    routes = list(g.routes(view))
    open_routes = list(g.register(view))
    via = tuple(open_routes)
    means = [[list(d), list(refs)] for d, refs in g.means(via).items()]
    means.sort(key=lambda row: json.dumps(row, sort_keys=True))
    returns = []
    for ties, witnesses in g.returns(view, via):
        rows = sorted((list(row) for row in ties),
                      key=lambda row: json.dumps(row, sort_keys=True))
        returns.append([rows, list(witnesses)])
    returns.sort(key=lambda row: json.dumps(row, sort_keys=True))
    return dict(routes=routes, open_routes=open_routes,
                means=means, returns=returns)


def _snapshot(world):
    view = _view(world)
    caps = _capabilities(world, view)
    return dict(view=_json(asdict(view)), routes=caps['routes'],
                open_routes=caps['open_routes'], means=caps['means'],
                returns=caps['returns'], capabilities=caps,
                body=_json(asdict(world.bodies[M])), free=dict(world.free))


def _pair(a, b):
    world = life.histories(0)

    def sheet(cue, private):
        _fresh(world)
        return world.turn(M, 'same', ROOM + cue, private=private, cost=15)

    first = sheet(a, True)
    for index, task in enumerate(life.DATA['tasks']):
        world.window()
        site = 'work-' + str(index)
        world.calculate(M, site, task)
        life.circulate(world, site)
    second = sheet(b, False)
    return world, first, second


def _third_turn(world):
    return world.turn(M, 'same', ROOM + CUE, private=True, cost=15)


def _remove_exercise(world, ref):
    p = world.people[M]
    hits = []
    for key, center in p.germ.centers.items():
        for index, item in enumerate(center.exercise):
            if item == ref:
                hits.append((key, index))
    need(len(hits) == 1, 'single exercise reference')
    key, index = hits[0]
    center = p.germ.centers[key]
    center.exercise.pop(index)
    return lambda: center.exercise.insert(index, ref)


def _third_act(world):
    caps = _capabilities(world, _view(world))
    receipt = _third_turn(world)
    return dict(capabilities=caps, attempt=receipt.motion.target,
                issued=receipt.issued, rivals=receipt.motion.rivals,
                contenders=receipt.motion.contenders,
                through=receipt.motion.parents,
                packet=world.people[M].packet())


def _restart_act(world):
    _fresh(world)
    caps = _capabilities(world, _view(world))
    receipt = world.turn(M, 'same', ROOM + CUE, private=True, cost=15)
    return dict(capabilities=caps, attempt=receipt.motion.target,
                issued=receipt.issued, rivals=receipt.motion.rivals,
                contenders=receipt.motion.contenders,
                parents=receipt.motion.parents,
                packet=world.people[M].packet())


def _reject_probe(world, pair, proposal, *, shorter=False):
    trial = deepcopy(world)
    trial.window()
    if 'same' in trial.surfaces:
        key = str(len(trial.events))
        while key in trial.surfaces:
            key += '_'
        trial.surfaces[key] = trial.surfaces.pop('same')
    surface = trial.lay('same', PAGE, *pair)
    view = surface.view('same', ROOM + CUE, False, True, True)
    if shorter:
        view = replace(view, sample=(16, 45, 48, 0))  # same handle, neither end fits
    before = digest(trial.state())
    try:
        trial.people[M].prepare(view, proposal)
    except ValueError as exc:
        return dict(error=type(exc).__name__, message=str(exc),
                    unchanged=digest(trial.state()) == before)
    raise RuntimeError('invalid proposal accepted')


def run():
    need(support.Participant is nucleus.Participant, 'support participant')
    need(household.Participant is nucleus.Participant, 'household participant')
    replay_pairs, cases, cuts = [], {}, {}

    # 1. Port of the precedence audit with updated observations.
    w1, _ = life.form(0)
    w1.window()
    w1.lay('req_no_room', PAGE, 16, 48)
    r_no = w1.turn(M, 'req_no_room', (), private=True, cost=10)
    w1.lay('req_in_room', PAGE, 16, 48)
    r_in = w1.turn(M, 'req_in_room', ROOM, private=True, cost=10)
    pkt_in = w1.people[M].packet()
    contenders = tuple(tuple(x) for x in r_in.motion.contenders)
    need(len(contenders) == 2, 'two full contenders')
    full_ordinary = next((x for x in contenders if x[-1] == '56/8'), None)
    full_condition = next((x for x in contenders if x[-1] == '51/13'), None)
    need(full_ordinary and full_condition
         and full_ordinary[0] == full_condition[0], 'full courses')
    shared = (full_ordinary[0],)
    need(shared == ('16/48',) and full_ordinary[-1] == '56/8'
         and full_condition[-1] == '51/13', 'exact full courses')
    need(tuple(r_no.issued) == full_ordinary, 'without room full 56/8')
    need(tuple(r_in.issued) == shared, 'inside room shared origin')
    need(set(contenders) == {full_ordinary, full_condition},
         'inside room two contenders')
    need(len(r_in.motion.rivals) == 2
         and set(tuple(tuple(x) for x in r_in.motion.rivals))
         == {full_ordinary, full_condition}, 'inside room full rivals')
    need(pkt_in is not None and pkt_in.get('practical_options') == [],
         'inside room packet fresh site')
    need(len(pkt_in['contenders']) == 2
         and set(tuple(tuple(x) for x in pkt_in['contenders']))
         == {full_ordinary, full_condition}, 'inside room packet contenders')

    w2, _ = life.form(0)
    w2.window()
    w2.lay('both_page', PAGE, 16, 48)
    r_both = w2.turn(M, 'both_page', ROOM, private=True, cost=15)
    pkt_both = w2.people[M].packet()
    need(tuple(r_both.issued) == shared, 'fresh room both shared origin')
    need(set(tuple(tuple(x) for x in r_both.motion.contenders))
         == {full_ordinary, full_condition}, 'fresh room both contenders')
    need(pkt_both is not None and pkt_both.get('practical_options') == []
         and len(pkt_both['contenders']) == 2
         and set(tuple(tuple(x) for x in pkt_both['contenders']))
         == {full_ordinary, full_condition}
         and set(tuple(tuple(x) for x in r_both.motion.rivals))
         == {full_ordinary, full_condition}, 'fresh room both packet')

    w3, _ = life.form(0)
    stops, sales = [], []
    for index in range(5):
        w3.window({**w3.free, M: 30})
        w3.lay('loose_%d' % index, PAGE, 16, 48)
        receipt = w3.turn(M, 'loose_%d' % index, ROOM, private=True, cost=15)
        sales.append(w3.piece(M, 'rush_%d' % index))
        stops.append(tuple(receipt.issued))
        negative = w3.lay('neg_%d' % index, PAGE, 16, 48)
        view = negative.view('neg_%d' % index, ROOM, False, True, False)
        attempt = w3.people[M].prepare(view)
        negative.apply(attempt.words)
        w3.people[M].settle(
            attempt, Result(True, (0, 0, 0), (),
                            (('purse', 150, 0), ('comfort', 5, 0))))
    pkt_5 = w3.people[M].packet()
    need(stops == [shared] * 5, 'five shared origin stops')
    need(sales == [False] * 5, 'five unpaid pieces')
    need(pkt_5 is not None and tuple(pkt_5['target']) == shared,
         'bodily change packet')
    need([tuple(row) for row in pkt_5['changes']]
         == [('purse', 150, 0), ('comfort', 5, 0)], 'packet changes')
    need(set(tuple(tuple(x) for x in pkt_5['contenders']))
         == {full_ordinary, full_condition}
         and pkt_5.get('practical_options') == [], 'no utility preference')

    w4 = deepcopy(w2)
    for center in w4.people[M].germ.centers.values():
        for course in (full_condition, shared, ('+5/-5',)):
            center.exclusions.append((1, ROOM, course))
    w4.lay('after_exclusions', PAGE, 16, 48)
    r_excl = w4.turn(M, 'after_exclusions', ROOM, private=True, cost=15)
    need(tuple(r_excl.issued) == full_ordinary,
         'exclusions leave full ordinary 56/8')
    need(tuple(tuple(x) for x in r_excl.motion.contenders)
         == (full_ordinary,), 'exclusions full condition removed')

    w5, _ = life.form(0)
    p5 = w5.people[M]
    s5 = w5.lay('orient_site', PAGE, 16, 48)
    v5 = s5.view('orient_site', ROOM, False, True, False)
    w5.lay('ord_seed', PAGE, 16, 48)
    r_ord = w5.turn(M, 'ord_seed', (), private=True, cost=10)
    need(tuple(r_ord.issued) == full_ordinary, 'recorded ordinary 56/8')
    orient_motion = Motion(r_ord.issued, tuple(p5.germ.routes(v5)),
                           (r_ord.ref,), effort=1, orientation=r_ord.ref)
    fake_ref = len(p5.log) + 1
    fake = Receipt(fake_ref, v5, orient_motion, r_ord.issued,
                   Result(True, (0, 0, 0)), (r_ord.ref, r_ord.ref))
    p5.germ.history[fake_ref] = fake
    for key in p5.germ.routes(v5):
        p5.germ.centers[key].exercise.append(fake_ref)
    p5.ruh.active.setdefault('orient_site', []).append(fake_ref)
    tip_attempt = p5.prepare(v5)
    need(tuple(tip_attempt.words) == shared
         and set(tuple(tuple(x) for x in tip_attempt.motion.contenders))
         == {full_ordinary, full_condition}
         and set(tuple(tuple(x) for x in tip_attempt.motion.rivals))
         == {full_ordinary, full_condition}, 'invalid tip still tie')

    replay_pairs.extend(replays(w1) + replays(w2) + replays(w3))
    cases['precedence'] = dict(
        required_without_room_milieu=tuple(r_no.issued),
        required_inside_room_milieu=tuple(r_in.issued),
        inside_room_contenders=tuple(tuple(x) for x in r_in.motion.contenders),
        inside_room_rivals=tuple(tuple(x) for x in r_in.motion.rivals),
        inside_room_packet=pkt_in,
        fresh_room_both=dict(issued=tuple(r_both.issued),
                             contenders=tuple(tuple(x) for x in r_both.motion.contenders),
                             packet=pkt_both),
        five_unanswered=dict(stops=stops, sales=sales, packet=pkt_5),
        center_exclusions_nonreplayable=dict(
            replayable=False, issued=tuple(r_excl.issued),
            contenders=tuple(tuple(x) for x in r_excl.motion.contenders)),
        injected_invalid_tip_nonreplayable=dict(
            replayable=False, words=tuple(tip_attempt.words),
            contenders=tuple(tuple(x) for x in tip_attempt.motion.contenders),
            rivals=tuple(tuple(x) for x in tip_attempt.motion.rivals),
            sources=(r_ord.ref, r_ord.ref), other_site='ord_seed'),
        replay_worlds=['w1', 'w2', 'w3'],
        nonreplayable_probes=['center_exclusions', 'injected_invalid_tip'],
    )

    # 2. Different histories, identical present capabilities and access.
    specs = (('first', ('bell',), ('cart',)),
             ('reverse', ('cart',), ('bell',)),
             ('equal', (), ()))
    preworlds, snapshots, post, arm_results = {}, {}, {}, {}
    cut_refs = {}
    for label, a, b in specs:
        world, first, second = _pair(a, b)
        need((first.issued, second.issued) == (full_ordinary, full_condition),
             'same earlier work')
        if label != 'equal':
            cut_refs[label] = (first if a == CUE else second).ref
        _fresh(world)
        preworlds[label] = world
        snapshots[label] = _snapshot(world)
    need(snapshots['first'] == snapshots['reverse'] == snapshots['equal'],
         'identical pre-third state')
    need(snapshots['first']['open_routes'] and snapshots['first']['means']
         and snapshots['first']['returns'], 'pre-third routes powers')
    for label in ('first', 'reverse', 'equal'):
        replay_pairs.extend(replays(preworlds[label]))
        world = deepcopy(preworlds[label])
        receipt = _third_turn(world)
        packet = world.people[M].packet()
        arm_results[label] = dict(
            attempt=tuple(receipt.motion.target), issued=tuple(receipt.issued),
            rivals=tuple(tuple(x) for x in receipt.motion.rivals),
            contenders=tuple(tuple(x) for x in receipt.motion.contenders),
            through=tuple(receipt.motion.parents), packet=packet)
        post[label] = world
        replay_pairs.extend(replays(world))
    need(all(len(arm_results[name]['rivals']) == 2 for name in arm_results)
         and set(arm_results['first']['rivals'])
         == set(arm_results['reverse']['rivals'])
         == set(arm_results['equal']['rivals'])
         == {full_ordinary, full_condition}, 'both courses stay rivals')
    need(arm_results['first']['issued'] == full_ordinary
         and arm_results['first']['contenders'] == (full_ordinary,),
         'first full 56/8 commands')
    need(arm_results['reverse']['issued'] == full_condition
         and arm_results['reverse']['contenders'] == (full_condition,),
         'reverse full 51/13 commands')
    equal = arm_results['equal']
    need(equal['issued'] == shared
         and set(equal['contenders']) == {full_ordinary, full_condition},
         'equal tied shared origin')
    equal_packet = equal['packet']
    need(equal_packet is not None
         and tuple(equal_packet['target']) == shared
         and set(tuple(tuple(x) for x in equal_packet['contenders']))
         == {full_ordinary, full_condition}, 'tie packet both contenders')
    options = equal_packet['practical_options']
    need(len(options) == 2, 'both sourced practical options')
    sourced = set()
    for option in options:
        marks = tuple(option['marks'])
        source = post['equal'].people[M].germ.history[option['source']]
        need(marks in (full_ordinary, full_condition)
             and tuple(source.issued) == marks
             and option['source'] in option['orientations']
             and equal_packet['at'] in option['orientations'],
             'option full mark source')
        sourced.add(marks)
    need(sourced == {full_ordinary, full_condition}, 'both options sourced')

    for label, expected in (('first', full_ordinary), ('reverse', full_condition)):
        ref = cut_refs[label]
        source = preworlds[label].people[M].germ.history[ref]
        need(source.issued == expected and set(CUE) <= set(source.view.milieu),
             'cut the actual cue-bearing exercise')
        record = cut(
            preworlds[label],
            lambda world, ref=ref: _remove_exercise(world, ref),
            _third_act)
        intact, removed = record['intact_observation'], record['cut_observation']
        need(intact['issued'] == expected
             and tuple(intact['contenders']) == (expected,), label + ' intact')
        need(removed['issued'] == shared
             and set(removed['contenders']) == {full_ordinary, full_condition}
             and set(removed['rivals']) == {full_ordinary, full_condition}
             and removed['packet'] is not None
             and set(tuple(tuple(x) for x in removed['packet']['contenders']))
             == {full_ordinary, full_condition}, label + ' cut tie')
        need(intact['capabilities'] == removed['capabilities']
             == snapshots[label]['capabilities'], label + ' powers preserved')
        need(record['before'] == record['restored']
             and record['before'] != record['removed']
             and record['finish'] == record['restored_finish']
             and record['cut_start'] != record['start'], label + ' restoration')
        cuts['exercise_' + label] = dict(record, removed_ref=ref)
    cases['decisive_exercises'] = dict(
        same_present=True,
        pre_third_snapshot=snapshots['first'],
        first=arm_results['first'],
        reverse=arm_results['reverse'],
        equal=equal,
    )

    # 3. Sourced orientations, restarts, cuts and rejections.
    tie_world, tie_packet = post['equal'], equal_packet
    branches, rejections = {}, {}
    for option in options:
        marks = tuple(option['marks'])
        label = 'ordinary' if marks == full_ordinary else 'condition'
        proposal = dict(packet=digest(tie_packet),
                        practical_option_id=option['option_id'],
                        course_orientation=tie_packet['at'])
        short = _reject_probe(tie_world, (16, 48), proposal, shorter=True)
        need(short['unchanged'] and short['message'] == 'course unavailable on this surface',
             label + ' same handle, incompatible bounds')
        need(set(proposal) == {'packet', 'practical_option_id',
                               'course_orientation'}, 'proposal shape')
        world = deepcopy(tie_world)
        _fresh(world)
        surface = world.surfaces['same']
        view = surface.view('same', ROOM + CUE, False, True, True)
        p = world.people[M]
        attempt = p.prepare(view, proposal)
        need(tuple(attempt.words) == marks
             and attempt.motion.orientation == tie_packet['at'],
             label + ' sourced orientation')
        body = world.bodies[M]
        before_free = world.free[M]
        minutes = 15
        blocked = minutes > before_free
        made = bool(attempt.words) and body.exert(attempt.motion.effort, blocked)
        surface.moving = ()
        if made:
            surface.apply(attempt.words)
            world.spend(M, minutes)
        receipt = p.settle(attempt, Result(made, (body.strain,) * 3))
        world.events.append(dict(site='same', actor=M, ref=receipt.ref,
                                 saw=view.matter, issued=receipt.issued,
                                 minutes=minutes if made else 0,
                                 machine=world.machine))
        need(made is True and tuple(receipt.issued) == marks
             and tuple(surface.marks) == marks
             and before_free - world.free[M] == minutes, label + ' exercise')
        oriented = dict(attempt=tuple(attempt.motion.target),
                        issued=tuple(receipt.issued),
                        parents=tuple(receipt.motion.parents),
                        orientation=receipt.motion.orientation,
                        contenders=tuple(tuple(x) for x in receipt.motion.contenders),
                        rivals=tuple(tuple(x) for x in receipt.motion.rivals),
                        marks=tuple(surface.marks), spent=minutes,
                        remaining=world.free[M], packet=p.packet())
        replay_pairs.extend(replays(world))

        restart_world = deepcopy(world)
        _fresh(restart_world)
        restart = restart_world.turn(M, 'same', ROOM + CUE,
                                     private=True, cost=15)
        need(tuple(restart.issued) == marks
             and tuple(restart.motion.parents) == (receipt.ref,)
             and len(restart.motion.rivals) == 2
             and set(tuple(tuple(x) for x in restart.motion.rivals))
             == {full_ordinary, full_condition},
             label + ' sourced restart')
        restarted = dict(attempt=tuple(restart.motion.target),
                         issued=tuple(restart.issued),
                         parents=tuple(restart.motion.parents),
                         contenders=tuple(tuple(x) for x in restart.motion.contenders),
                         rivals=tuple(tuple(x) for x in restart.motion.rivals),
                         packet=restart_world.people[M].packet())
        replay_pairs.extend(replays(restart_world))

        def remove_active(world, ref=receipt.ref):
            active = world.people[M].ruh.active.get('same', [])
            need(active.count(ref) == 1, 'single active oriented reference')
            index = active.index(ref)
            value = active.pop(index)
            return lambda: active.insert(index, value)

        record = cut(world, remove_active, _restart_act)
        intact, removed = record['intact_observation'], record['cut_observation']
        need(intact['issued'] == marks
             and tuple(intact['parents']) == (receipt.ref,),
             label + ' active intact')
        need(removed['issued'] == shared
             and set(removed['contenders']) == {full_ordinary, full_condition}
             and set(removed['rivals']) == {full_ordinary, full_condition}
             and removed['packet'] is not None
             and set(tuple(tuple(x) for x in removed['packet']['contenders']))
             == {full_ordinary, full_condition}, label + ' active cut tie')
        need(intact['capabilities'] == removed['capabilities'],
             label + ' active powers preserved')
        need(record['before'] == record['restored']
             and record['before'] != record['removed']
             and record['finish'] == record['restored_finish']
             and record['cut_start'] != record['start'],
             label + ' active restoration')
        cuts['orientation_' + label + '_active'] = record
        branches[label] = dict(option=option, proposal=proposal, shortened=short,
                               oriented=oriented, restarted=restarted)

    opt0 = options[0]
    prop0 = dict(packet=digest(tie_packet),
                 practical_option_id=opt0['option_id'],
                 course_orientation=tie_packet['at'])
    stale = _reject_probe(tie_world, (16, 48), dict(prop0, packet='0' * 64))
    bad = _reject_probe(tie_world, (16, 48),
                        dict(prop0, course_orientation=max(opt0['orientations']) + 1000))
    sample = _reject_probe(tie_world, (17, 47), prop0)
    need(stale['unchanged'] and stale['message'] == 'unavailable or stale packet',
         'stale packet rejected')
    need(bad['unchanged'] and bad['message'] == 'ungrounded option or orientation',
         'bad provenance rejected')
    need(sample['unchanged'] and sample['message'] == 'unavailable here',
         'incompatible sample rejected')
    rejections = dict(stale_packet=stale, bad_provenance=bad,
                      incompatible_sample=sample)
    cases['orientation'] = dict(packet=tie_packet, branches=branches,
                                rejections=rejections)

    for index, pair in enumerate(replay_pairs):
        need(len(pair) == 2 and pair[0] == pair[1], 'replay pair %d' % index)
    return _json(dict(cases=cases, cuts=cuts, replays=replay_pairs))
