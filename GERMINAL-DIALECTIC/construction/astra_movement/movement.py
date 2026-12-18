"""Material schedule and causal questions. No participant reads this schedule."""
from copy import deepcopy
from dataclasses import asdict, replace
import json

from germ import View, digest
from person import Person
from world import World, Body
from verify import check, fork

A, B, C, D = 'Salma', 'Noor', 'Rana', 'Jad'


def center(w, who=A):
    return next(iter(w.germs[who].centers.values()))


def attempt(w, who, peer, v, u):
    registered = w.germs[who].register(v)
    own, _ = w.pair(who, peer, v, u)
    return dict(registered=registered, stroke=asdict(own) if own else None,
                returned_to_peer=w.germs[peer].receipts[w.tick].else_return is not None)


def run(data, proposal, *, onward=None):
    def view(name, *lines):
        v = data[name]
        return View(tuple(v['x']), tuple(v['y']), tuple(v['milieu']),
                    tuple(tuple(s.split()) for s in lines))

    brass, linen, across, studs, tune, broken = map(
        view, ('brass', 'linen', 'distant', 'play', 'song', 'broken'))
    out = {}

    def early(second):
        w = World({A: Body('///'), B: Body('oo', stride=2), C: Body(), D: Body()})
        # Two histories of the same surface, different gains on a second one.
        # Jad has only met Rana before the compression.
        w.pair(A, B, brass, brass)
        w.pair(A, C, second, brass)
        w.pair(B, C, studs, studs)
        w.pair(C, D, linen, brass)
        w.pair(C, D, linen, linen)
        w.pair(A, C, brass, linen)
        w.pair(A, B, linen, brass)
        for body in w.bodies.values():
            body.stage = 1
        return w

    w = early(studs)
    g = w.germs[A]
    k = next(iter(g.centers))
    out['history'] = dict(span=center(w).span, members=list(center(w).members),
                          same_input={a: w.germs[a].register(studs) for a in (A, D)})
    check(g.register(studs) and not w.germs[D].register(studs), 'different gain histories')
    w.pair(A, D, brass, brass, load=25)
    out['compression'] = asdict(g.receipts[w.tick])
    out['gate'] = fork(w, lambda z: center(z).gates.pop(),
                       lambda z, item: center(z).gates.append(item),
                       lambda z: attempt(z, A, B, brass, linen))
    out['redirect'] = attempt(w, A, C, brass, studs)
    check(not out['redirect']['registered'] and out['redirect']['stroke']['delta'] < 0
          and out['redirect']['returned_to_peer'], 'actual counterstroke')
    out['crossing'] = fork(w, lambda z: z.germs[A].centers.pop(k),
                           lambda z, item: z.germs[A].centers.update({k: item}),
                           lambda z: attempt(z, A, B, tune, linen))
    out['pitch'] = attempt(w, A, B, tune, linen)
    out['scrambled'] = attempt(w, A, B, broken, linen)
    check(out['pitch']['registered'] and not out['scrambled']['registered']
          and not g.register(across), 'surface or registration leak')

    for field in ('access', 'sensing'):
        z = deepcopy(w)
        setattr(z.bodies[A], field, False)
        before = digest(z.germs[A].state())
        y = z.reach(A, B, across, linen)
        after = digest(z.germs[A].state())
        check(y and before == after, 'null intake')
        out[field+'_absent'] = dict(event=z.tick, incoming=y.delta, before=before, after=after)
    w.reach(A, B, across, linen)
    at = w.tick
    out['distal'] = asdict(g.receipts[at])
    check(g.register(across) and not g.register(brass), 'indiscriminate reopening')
    out['distinction'] = fork(w, lambda z: center(z).gates[0].exceptions.pop(at),
                              lambda z, x: center(z).gates[0].exceptions.update({at: x}),
                              lambda z: attempt(z, A, B, across, linen))
    attempt(w, A, B, across, linen)

    # Two players see parallel directions and receive just the audible strip
    # from the other side of the table. Equal exposure with no free hand.
    idle = deepcopy(w)
    idle.bodies[A].stamina = 0
    # Same vigorous body and same peer returns with a narrower prior relation.
    # From here the matched alternative gets the very same occasions.
    narrow = early(linen)
    narrow.pair(A, D, brass, brass, load=25)
    narrow.pair(A, C, brass, studs)
    narrow.pair(A, B, tune, linen)
    narrow.pair(A, B, broken, linen)
    narrow.reach(A, B, across, linen)
    narrow.pair(A, B, across, linen)
    check(narrow.bodies == w.bodies, 'different bodily conditions')
    for z in (w, idle, narrow):
        for left, right, strip in data['lessons']:
            z.pair(A, B, view('play', left, right), view('play', strip))
        for left, right, strip in data['lessons']:
            z.pair(B, C, view('play', left, right), view('play', strip))
    one, two = g.receipts[at+2], idle.germs[A].receipts[at+2]
    check(one.view == two.view and one.else_return == two.else_return and not two.own_act,
          'unmatched exposure')
    idle.bodies[A].stamina = w.bodies[A].stamina
    lead = view('print', 'we set hold red now today', 'we set wait today')
    reply = view('print', 'hold blue now')

    def exchange(z):
        x, y = z.trade(A, B, lead, reply)
        return dict(first=asdict(x) if x else None, response=asdict(y) if y else None,
                    resumed=asdict(z.germs[A].receipts[z.tick].resumed)
                    if z.germs[A].receipts[z.tick].resumed else None,
                    links=center(z).bonds.get(z.bodies[B].stamp, [])[:])
    alternate = narrow.germs[A].receipts[at+2]
    check(alternate.else_return == one.else_return and alternate.view == one.view
          and not alternate.own_act and not center(narrow).work.forms, 'prior aperture')
    out['aperture'] = dict(engaged=asdict(one), idle=asdict(two), later_idle=exchange(idle),
                           narrower=asdict(alternate), earlier_span=center(narrow).span)
    out['means'] = fork(w, lambda z: center(z).work.forms.pop(),
                        lambda z, item: center(z).work.forms.append(item), exchange)
    out['other'] = fork(w, lambda z: center(z, B).work.forms.pop(),
                        lambda z, item: center(z, B).work.forms.append(item), exchange)
    out['joint'] = exchange(w)
    check(out['joint']['links'] and out['joint']['response']['maker']
          and not out['aperture']['later_idle']['first']['maker'], 'joint derivation')

    # Same supply, absent inscription on the next beat, then an independently
    # exercisable line. A denied writer can keep the power without the sheet.
    def press(z):
        stock = z.press.stock
        key = z.publish(A, B, lead)
        link = z.events[-1]['link']
        early = z.fill(B, key, broken)
        pending = z.press.read(A, key)
        late = z.fill(B, key, reply)
        played = z.read_back(A, C, key, view('print', 'hold red now pale blue'), linen)
        return dict(link=link, cost=stock-z.press.stock, early=early, pending=pending,
                    late=late, visible=z.press.read(A, key), reprise=played.words if played else None)
    out['prospective'] = fork(w, lambda z: center(z).bonds.pop(z.bodies[B].stamp),
                              lambda z, item: center(z).bonds.update({z.bodies[B].stamp: item}), press)
    closed = deepcopy(w)
    key = closed.publish(A, B, lead)
    closed.press.admitted.remove(B)
    check(not closed.fill(B, key, reply) and closed.germs[B].register(reply), 'closure')
    out['closure'] = closed.events[-1]
    out['printing'] = press(w)
    check(out['printing']['late'] and not out['printing']['early']
          and out['printing']['cost'] == 2 and out['prospective']['cut']['cost'] == 1,
          'material opening')
    out['sheets'] = w.press.events
    return finish(w, view, proposal, out, onward)


def finish(w, view, proposal, out, onward):
    # A new line in the former rhythm. Only the current local packet may
    # supply the two operands of the proposed utterance.
    now = view('song', 'lift fast now')
    w.pair(A, C, now, view('linen'))
    g = w.germs[A]
    packet = g.packet()
    if proposal is None:
        return packet
    out['packet'] = packet
    reply = view('song', 'hold steady now')

    def rejected(actor, value):
        before = digest(actor.state())
        try:
            actor.propose(value)
        except ValueError:
            return before == digest(actor.state())
        return False

    gated = deepcopy(w)
    gated.pair(A, B, view('brass', 'lift fast now'), view('linen'))
    invalid = [dict(proposal, take=[[999, 0, 1], [w.tick, 1, 3]]),
               dict(proposal, take=[[26, 0, 50], [w.tick, 1, 3]]),
               dict(proposal, take=[[26, False, 1], [w.tick, 1, 3]]),
               dict(proposal, effect=True)]
    check(gated.germs[A].packet() is None and rejected(gated.germs[A], proposal)
          and all(rejected(g, x) for x in invalid), 'proposal overreach')
    used = deepcopy(g)
    used.propose(proposal)
    check(rejected(used, proposal), 'duplicate proposal')

    def play(z, **kw):
        x, y = z.trade(A, B, now, reply, **kw)
        return dict(line=x.words, source=x.origin,
                    answer=y.words if y else None, remaining=z.bodies[A].stamina)

    bypass = deepcopy(w)
    bypass.germs[A].centers.pop(next(iter(g.centers)))
    # Exogenous substitution of a verb, given only the current phrase.
    rival = play(bypass, generic=('hold',) + now.lines[0][1:])
    plain = play(deepcopy(w))
    actual = play(w, proposal=proposal)
    check(rejected(g, proposal) and actual['answer'] and plain['answer'] != actual['answer']
          and actual['answer'] == rival['answer'] and actual['line'] == rival['line'],
          'semantic consumer or rival')
    out['expression'] = dict(proposed=actual, unassisted=plain, generic=rival)

    if onward:
        out['continuation'] = onward(w, view)

    # Independent cold reduction of each actor from only local receipts
    # and the accepted cut at its original position. No learned snapshots.
    out['replay'] = {}
    for who, actor in w.people.items():
        log = []
        turns = dict(actor.log())
        for ref in sorted(actor.germ.receipts.keys() | turns.keys()):
            if ref in turns:
                log.append(turns[ref])
                continue
            event = w.events[ref-1]
            if 'proposal' in event and event['parties'][0] == who:
                log.append(event['proposal'])
            log.append(asdict(actor.germ.receipts[ref]))
        replay = Person.replay(json.loads(json.dumps(log)))
        before, after = digest(actor.state()), digest(replay.state())
        check(before == after, 'cold local history')
        out['replay'][who] = dict(source=digest(log), live=before, cold=after)
    out['final'] = digest(w.state())
    return out
