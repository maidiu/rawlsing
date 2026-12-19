"""R101/R102 household projection. Physical amounts here are fixture units."""
from copy import deepcopy
from dataclasses import replace

from checks import check, cold, fork, without
from fixture import prior, view
from germ import digest
from world import World

BUY = ('ma', 'ka')
CARE = ('la', 'ti', 'so')
PRICE = 25
FULL_REPLY = ('reach',) + CARE + ('reach',)


class Household(World):
    def __init__(self, inputs=3):
        super().__init__('mother', 'nadia')
        self.ledger = dict(stock=3, held=0, money=200, inputs=inputs,
                           father=0.0, neighbor=0.0, bought=0, fed=0)
        self.bodies['nadia'].levels = {'nutrition': 50, 'comfort': 50}

    def state(self):
        out = super().state()
        out['ledger'] = dict(self.ledger)
        return out


def workshop_center(w):
    p = w.people['mother']
    return next(c for c in p.germ.centers.values()
                if any(p.germ.history[i].view.place == 'workshop' for i in c.contacts))


def train_household(w):
    m = w.people['mother']
    for idx, (surf, h) in enumerate((('hall', 'oak'), ('weave', 'oak'), ('hall', 'oak'))):
        check(w.ledger['stock'] >= 1 and w.ledger['money'] >= PRICE, 'affordable stock')
        r = w.step('mother', view(surf, 'workshop', pulse=(h,), handles=(h,),
                                  milieu=('market',)))
        check(r.issued == (h,) and m.packet() is None, 'pulse handle')
        r = w.step('mother', view('weave' if surf == 'hall' else 'hall', 'workshop',
                                  matter=(h,) + BUY + (h,), beside=(h,),
                                  milieu=('market',)), write='buy_%d' % idx)
        check(r.issued and BUY[:len(r.issued)] == r.issued and m.packet() is None,
              'market return')
        w.ledger['stock'] -= 1
        w.ledger['held'] += 1
        w.ledger['money'] -= PRICE
        w.ledger['bought'] += 1
        if idx == 1:
            check(list(m.germ.routines(workshop_center(w))) == [], 'routine before third')
    c = workshop_center(w)
    check(list(m.germ.routines(c)) == [(('oak',), (2, 4, 6))], 'routine refs')
    check(all(not list(m.germ.openings(cc)) for cc in m.germ.centers.values()),
          'transferable openings')
    check((w.ledger['stock'], w.ledger['held'], w.ledger['money']) == (0, 3, 125),
          'training ledger')
    return c


def early_feeds(w):
    for i in range(3):
        check(w.ledger['held'] > 0, 'held for early feed')
        act = w.step('mother', view('play', 'home', pulse=('feed',), milieu=('home',)),
                     write='feed_%d' % i, duration=1)
        check(act.issued == ('feed',), 'early delivery')
        r = w.step('nadia', view('play', 'home', milieu=('home',)),
                   read='feed_%d' % i, delta={'nutrition': 10})
        check(r.result.changes == (('nutrition', 50 + 10 * i, 60 + 10 * i),),
              'early feed delta')
        w.ledger['held'] -= 1
        w.ledger['fed'] += 1
        w.advance(1)
    check(w.bodies['nadia'].levels == {'nutrition': 80, 'comfort': 50}
          and w.ledger['held'] == 0 and not w.traces, 'early feeds empty holdings')


def mother_care(w):
    prior(w, 'mother', place='home_prior', core=CARE)
    w.step('nadia', view('play', 'home', pulse=('oh',), milieu=('home',)),
           write='n_init', duration=2)
    w.step('mother', view('play', 'home', milieu=('home',)),
           read='n_init', write='m_init', duration=2)
    w.step('nadia', view('brass', 'home', milieu=('home',)),
           read='m_init', write='n_init2', duration=2)
    w.advance(2)
    check(all(k not in w.traces for k in ('n_init', 'm_init', 'n_init2')),
          'initial coupling expiry')


def background(w):
    for window in range(2):
        w.ledger['father'] += 0.25
        w.ledger['neighbor'] += 0.25
        if window == 0:
            produced = min(w.ledger['inputs'], 3)
            w.ledger['inputs'] -= produced
            w.ledger['stock'] += produced
        check(w.ledger['held'] == 0 and w.ledger['fed'] == 3, 'no automatic buy')


def setup(inputs):
    w = Household(inputs)
    train_household(w)
    early_feeds(w)
    mother_care(w)
    background(w)
    check(w.ledger['father'] == 0.5 and w.ledger['neighbor'] == 0.5,
          'background wages')
    check(w.ledger['stock'] == (3 if inputs else 0)
          and w.ledger['money'] == 125 and w.ledger['held'] == 0,
          'background production')
    return w, workshop_center(w)


def buy_routine(w):
    before = w.ledger['bought']
    issued = []
    for _ in range(2):
        handles = ('oak',) if w.ledger['stock'] >= 1 and w.ledger['money'] >= PRICE else ()
        r = w.step('mother', view('hall', 'workshop', handles=handles,
                                  milieu=('market',)))
        issued.append(list(r.issued))
        check(w.people['mother'].packet() is None, 'routine window focus')
        if r.issued:
            check(r.issued == ('oak',), 'spend only on issued oak')
            w.ledger['stock'] -= 1
            w.ledger['held'] += 1
            w.ledger['money'] -= PRICE
            w.ledger['bought'] += 1
    check(w.ledger['bought'] - before == len([x for x in issued if x]), 'buy count')
    return dict(issued=issued, bought=w.ledger['bought'] - before,
                stock=w.ledger['stock'], held=w.ledger['held'],
                money=w.ledger['money'], food_total=w.ledger['stock'] + w.ledger['held'])


def final_feed(w):
    r_pulse = w.step('nadia', view('play', 'home', pulse=('reach',), milieu=('home',)),
                     write='n_need', duration=1)
    check(r_pulse.issued == ('reach',), 'reach pulse')
    if w.ledger['held'] <= 0:
        r = w.step('nadia', view('play', 'home', milieu=('home',)), read='final_feed')
        check(not r.view.matter and not r.result.changes, 'no delivery')
        w.advance(1)
        return dict(fed=False, pulse=r_pulse.ref, feed=None, response=[], final_words=[], final_issued=[])
    m_resp = w.step('mother', view('play', 'home', milieu=('home',)),
                    read='n_need', write='final_feed', duration=1)
    check(m_resp and m_resp.issued == FULL_REPLY, 'mother full response')
    w.ledger['held'] -= 1
    w.ledger['fed'] += 1
    r_feed = w.step('nadia', view('play', 'home', milieu=('home',)),
                    read='final_feed', delta={'nutrition': 15})
    check(r_feed.result.changes == (('nutrition', 80, 95),), 'final feed delta')
    check(r_feed.result.strain == (0, 0, 0), 'final feed strain')
    w.advance(1)
    check(all(k not in w.traces for k in ('n_need', 'final_feed')), 'final expiry')
    return dict(fed=True, pulse=r_pulse.ref, feed=r_feed.ref,
                response=list(m_resp.issued), final_words=list(r_feed.view.matter),
                final_issued=list(r_feed.issued))


def reach_option(p):
    pkt = p.packet()
    check(pkt is not None, 'missing packet')
    rows = [o for o in pkt.get('practical_options', []) if o['marks'] == ['reach']]
    check(len(rows) == 1, 'one reach option')
    return pkt, rows[0]


def proposal(w, ref):
    pkt = w.people['nadia'].packet()
    check(pkt is not None, 'proposal packet')
    row = next(o for o in pkt.get('practical_options', []) if o['marks'] == ['reach'])
    return dict(packet=digest(pkt), practical_option_id=row['option_id'],
                course_orientation=ref)


def household():
    w, c = setup(3)
    pre_routine = deepcopy(w)
    routine = buy_routine(w)
    check(routine['issued'] == [['oak'], ['oak']] and routine['bought'] == 2
          and routine['stock'] == 1 and routine['held'] == 2
          and routine['money'] == 75 and routine['food_total'] == 3,
          'natural routine ledger')
    feed = final_feed(w)
    check(feed['fed'] and w.ledger['held'] == 1 and w.ledger['fed'] == 4
          and w.bodies['nadia'].levels['nutrition'] == 95, 'final feed ledger')

    pre = deepcopy(w)
    pre_digest = digest(pre.state())
    pkt, row = reach_option(pre.people['nadia'])
    check(row['source'] == feed['pulse'] and pkt['at'] == feed['feed'],
          'option anchors')
    check(set(row['orientations']) == {row['source'], pkt['at']}, 'orientations')

    def branch(kind, matter=False):
        b = deepcopy(pre)
        check(digest(b.state()) == pre_digest, 'equal prestate')
        p = b.people['nadia']
        rep_ref = None
        if kind != 'none':
            pkt_b, row_b = reach_option(p)
            ref = row_b['source'] if kind == 'source' else pkt_b['at']
            prop = dict(packet=digest(pkt_b), practical_option_id=row_b['option_id'],
                        course_orientation=ref)
            r_rep = b.step('nadia', view('play', 'home', milieu=('home',)), proposal=prop)
            check(r_rep.issued == ('reach',) and not b.traces, 'silent rehearsal')
            rep_ref = r_rep.ref
        else:
            b.step('nadia', view('play', 'home', milieu=('home',)))
        v = view('play', 'home', milieu=('home',))
        if matter:
            v = view('play', 'home', milieu=('home',), matter=tuple(feed['final_words']))
        r_call = b.step('nadia', v, write='child_signal', duration=2)
        return dict(pre=pre_digest, rep_ref=rep_ref, issued=list(r_call.issued), replay=cold(b))

    source = branch('source')
    at = branch('at')
    at_answer = branch('at', matter=True)
    none = branch('none')
    plain_answer = branch('none', matter=True)
    check(source['issued'] == ['reach'] and at['issued'] == []
          and at_answer['issued'] == ['reach'] and none['issued'] == []
          and plain_answer['issued'] == list(CARE),
          'orientation behavior')
    check(digest(w.state()) == pre_digest, 'prestate untouched')

    busy = deepcopy(pre)
    prop_src = proposal(busy, row['source'])
    r_busy = busy.step('nadia', view('play', 'home', milieu=('home',)),
                       proposal=prop_src, busy=True)
    r_busy_call = busy.step('nadia', view('play', 'home', milieu=('home',)),
                            write='child_signal', duration=2)
    check(r_busy.issued == () and r_busy_call.issued == (), 'busy rehearsal')

    cut_base = deepcopy(pre)
    cut_base.step('nadia', view('play', 'home', milieu=('home',)),
                  proposal=proposal(cut_base, row['source']))

    def follow_cut(s):
        r = s.step('nadia', view('play', 'home', milieu=('home',)),
                   write='child_signal', duration=2)
        return dict(issued=list(r.issued))

    orient_cut = without(cut_base, lambda s: s.people['nadia'].ruh.active['home'], follow_cut)
    check(orient_cut['whole']['issued'] == ['reach']
          and orient_cut['cut']['issued'] == []
          and orient_cut['after'] == orient_cut['restored'], 'orientation cut')

    final_ref = feed['feed']

    def drop_changes(s):
        p = s.people['nadia']
        r = p.germ.history[final_ref]
        old = r.result.changes
        p.germ.history[final_ref] = replace(r, result=replace(r.result, changes=()))
        return old

    def put_changes(s, old):
        p = s.people['nadia']
        r = p.germ.history[final_ref]
        p.germ.history[final_ref] = replace(r, result=replace(r.result, changes=old))

    def inspect_delta(s):
        pkt_s = s.people['nadia'].packet()
        opts = [] if pkt_s is None else pkt_s.get('practical_options', [])
        r = s.people['nadia'].germ.history[final_ref]
        return dict(packet=pkt_s is not None,
                    row=any(o['marks'] == ['reach'] for o in opts),
                    practical=[o['marks'] for o in opts],
                    changes=[list(x) for x in r.result.changes],
                    sound=list(r.view.matter), ledger=dict(s.ledger))

    delta_fork = fork(pre, drop_changes, put_changes, inspect_delta)
    check(delta_fork['whole']['row'] and not delta_fork['cut']['row']
          and delta_fork['after'] == delta_fork['restored'], 'delta option availability')
    check(delta_fork['whole']['changes'] == [['nutrition', 80, 95]]
          and delta_fork['cut']['changes'] == [], 'delta changes')
    check(delta_fork['whole']['sound'] == delta_fork['cut']['sound']
          == list(FULL_REPLY), 'identical sound')
    check(delta_fork['whole']['ledger'] == delta_fork['cut']['ledger']
          == pre.ledger, 'ledger untouched')
    check(delta_fork['cut']['practical'] == []
          and delta_fork['whole']['practical'] == [['reach']], 'slice-only cut')
    standing = fork(cut_base, drop_changes, put_changes, follow_cut)
    check(standing['whole']['issued'] == ['reach'] and not standing['cut']['issued'],
          'later call still needs the bodily receipt after rehearsal')

    natural = deepcopy(pre)
    r_rep = natural.step('nadia', view('play', 'home', milieu=('home',)),
                         proposal=proposal(natural, row['source']))
    r_call = natural.step('nadia', view('play', 'home', milieu=('home',)),
                          write='child_signal', duration=2)
    check(r_rep.issued == ('reach',) and r_call.issued == ('reach',),
          'natural call')
    m_ans = natural.step('mother', view('play', 'home', milieu=('home',)),
                         read='child_signal', write='mother_care_reply', duration=2)
    check(m_ans and m_ans.issued == FULL_REPLY, 'independent mother reply')
    r_d2 = natural.step('nadia', view('play', 'home', milieu=('home',)),
                        read='mother_care_reply', delta={'comfort': 20})
    check(r_d2.issued == CARE and r_d2.result.changes == (('comfort', 50, 70),)
          and r_d2.result.strain == (0, 0, 0), 'depth two reply')
    check(natural.bodies['nadia'].levels == {'nutrition': 95, 'comfort': 70},
          'natural levels')

    after_call = deepcopy(pre)
    after_call.step('nadia', view('play', 'home', milieu=('home',)),
                    proposal=proposal(after_call, row['source']))
    after_call.step('nadia', view('play', 'home', milieu=('home',)),
                    write='child_signal', duration=2)
    check('child_signal' in after_call.traces, 'call trace present')

    def drop_trace(s):
        return s.traces.pop('child_signal')

    def put_trace(s, trace):
        s.traces['child_signal'] = trace

    def answer(s):
        m = s.step('mother', view('play', 'home', milieu=('home',)),
                   read='child_signal', write='mother_care_reply', duration=2)
        ok = bool(m and m.issued and 'mother_care_reply' in s.traces)
        if ok:
            r = s.step('nadia', view('play', 'home', milieu=('home',)),
                       read='mother_care_reply', delta={'comfort': 20})
        else:
            r = s.step('nadia', view('play', 'home', milieu=('home',)),
                       read='mother_care_reply')
        return dict(mother=list(m.issued), reply=list(r.issued), success=ok,
                    comfort=s.bodies['nadia'].levels['comfort'],
                    changes=[list(x) for x in r.result.changes])

    trace_fork = fork(after_call, drop_trace, put_trace, answer)
    check(trace_fork['whole']['mother'] == list(FULL_REPLY)
          and trace_fork['whole']['reply'] == list(CARE)
          and trace_fork['whole']['comfort'] == 70, 'whole answer')
    check(trace_fork['cut']['mother'] == [] and trace_fork['cut']['reply'] == []
          and trace_fork['cut']['comfort'] == 50, 'no comfort absent trace')
    check(trace_fork['after'] == trace_fork['restored'], 'trace fork restored')

    busy_m = deepcopy(after_call)
    m_busy = busy_m.step('mother', view('play', 'home', milieu=('home',)),
                         read='child_signal', write='mother_care_reply',
                         duration=2, busy=True)
    check(m_busy.issued == () and 'mother_care_reply' not in busy_m.traces,
          'busy mother response')
    r_busy_m = busy_m.step('nadia', view('play', 'home', milieu=('home',)),
                           read='mother_care_reply')
    check(r_busy_m.issued == () and busy_m.bodies['nadia'].levels['comfort'] == 50,
          'no comfort busy mother')

    def run_after_contacts(s):
        stock0 = s.ledger['stock']
        r_buy = buy_routine(s)
        f = final_feed(s)
        pkt_c = s.people['nadia'].packet() or {}
        row_c = next((o for o in pkt_c.get('practical_options', [])
                      if o['marks'] == ['reach']), None)
        prop = proposal(s, row_c['source']) if row_c else None
        s.step('nadia', view('play', 'home', milieu=('home',)), proposal=prop)
        rc = s.step('nadia', view('play', 'home', milieu=('home',)),
                    write='child_signal', duration=2)
        call = list(rc.issued)
        return dict(stock_initial=stock0, bought=r_buy['bought'], stock=r_buy['stock'],
                    held_after_buys=r_buy['held'], money=s.ledger['money'],
                    fed=f['fed'], nutrition=s.bodies['nadia'].levels['nutrition'],
                    call=call, contacts=len(workshop_center(s).contacts),
                    bought_total=s.ledger['bought'])

    contact_fork = without(pre_routine, lambda s: workshop_center(s).contacts,
                           run_after_contacts)
    check(contact_fork['whole']['bought'] == 2
          and contact_fork['cut']['bought'] == 0
          and contact_fork['after'] == contact_fork['restored'], 'routine causal')
    check(contact_fork['whole']['stock_initial'] == 3
          and contact_fork['cut']['stock_initial'] == 3, 'same world produces')
    check(contact_fork['cut']['contacts'] == 2
          and contact_fork['cut']['bought_total'] == 3
          and contact_fork['cut']['money'] == 125, 'transactions preserved')
    check(contact_fork['whole']['fed'] and not contact_fork['cut']['fed']
          and contact_fork['cut']['nutrition'] == 80, 'no final feed cut')
    check(contact_fork['whole']['call'] == ['reach']
          and contact_fork['cut']['call'] == [], 'no later call')
    check(contact_fork['after'] == contact_fork['restored'], 'contact fork restored')

    zero, zc = setup(0)
    z_routine = buy_routine(zero)
    check(z_routine['issued'] == [[], []] and z_routine['bought'] == 0
          and z_routine['stock'] == 0 and z_routine['held'] == 0
          and z_routine['money'] == 125, 'zero-input buys')
    check(list(zero.people['mother'].germ.routines(zc)) == [(('oak',), (2, 4, 6))],
          'zero-input intact routine')
    z_feed = final_feed(zero)
    check(not z_feed['fed'] and zero.bodies['nadia'].levels['nutrition'] == 80,
          'zero-input no feed')
    z_call = zero.step('nadia', view('play', 'home', milieu=('home',)),
                       write='child_signal', duration=2)
    check(z_call.issued == (), 'zero-input no call')

    negatives = {}
    for name, v, busy_flag in (
        ('site_mismatch', view('hall', 'home', handles=('oak',), milieu=('market',)), False),
        ('unavailable', view('hall', 'workshop', handles=('ash',), milieu=('market',)), False),
        ('busy', view('hall', 'workshop', handles=('oak',), milieu=('market',)), True),
        ('passive_beside', view('hall', 'workshop', beside=('oak',), milieu=('market',)), False),
    ):
        s = deepcopy(pre_routine)
        led = dict(s.ledger)
        r = s.step('mother', v, busy=busy_flag)
        check(r.issued == () and s.ledger == led, 'negative ' + name)
        negatives[name] = list(r.issued)

    cold_pre = cold(pre)
    cold_main = cold(natural)
    cold_zero = cold(zero)
    return dict(
        training=dict(ledger=dict(pre_routine.ledger),
                      routines=[[list(p), list(refs)]
                                for p, refs in pre_routine.people['mother'].germ.routines(c)]),
        routine=routine,
        final_feed=feed,
        background={k: pre_routine.ledger[k] for k in ('father', 'neighbor', 'stock')},
        pre_digest=pre_digest,
        orientations=dict(source=source, at=at, at_answer=at_answer, none=none,
                          plain_answer=plain_answer),
        busy_rehearsal=dict(issued=list(r_busy.issued), call=list(r_busy_call.issued)),
        orientation_cut=orient_cut,
        standing=standing,
        delta_fork=delta_fork,
        natural=dict(rehearsal=list(r_rep.issued), call=list(r_call.issued),
                     mother=list(m_ans.issued), depth2=list(r_d2.issued),
                     changes=[list(x) for x in r_d2.result.changes],
                     levels=dict(natural.bodies['nadia'].levels)),
        busy_mother=dict(issued=list(m_busy.issued), call=list(r_busy_m.issued),
                         comfort=busy_m.bodies['nadia'].levels['comfort']),
        trace_fork=trace_fork,
        contact_fork=contact_fork,
        zero=dict(routine=z_routine, feed=z_feed, call=list(z_call.issued),
                  ledger=dict(zero.ledger)),
        negatives=negatives,
        cold=dict(pre=cold_pre, main=cold_main, zero=cold_zero),
    )
