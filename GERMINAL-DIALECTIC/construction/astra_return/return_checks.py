from copy import deepcopy

from encounter import bank, encounter, follow
from bridge import M, R
from support import need, cut, replays
from germ import digest


def _cue(mark):
    a, b = mark.split('/')
    return int(a) + int(b)


def _remove_member(predicate, label):
    def remove(world):
        p = world.people[M]
        hits = []
        for key, center in p.germ.centers.items():
            for at, ref in enumerate(center.members):
                if predicate(p, ref):
                    hits.append((key, at, ref))
        need(len(hits) == 1, label)
        key, at, ref = hits[0]
        got = p.germ.centers[key].members.pop(at)
        need(got == ref, label)
        return lambda: p.germ.centers[key].members.insert(at, ref)
    return remove


def _remove_exercise(predicate, label):
    def remove(world):
        p = world.people[M]
        hits = []
        for key, center in p.germ.centers.items():
            for at, ref in enumerate(center.exercise):
                if predicate(p, ref):
                    hits.append((key, at, ref))
        need(len(hits) == 1, label)
        key, at, ref = hits[0]
        got = p.germ.centers[key].exercise.pop(at)
        need(got == ref, label)
        return lambda: p.germ.centers[key].exercise.insert(at, ref)
    return remove


def _remove_r_contact(world):
    p = world.people[R]
    hits = []
    for key, center in p.germ.centers.items():
        for at, ref in enumerate(center.contacts):
            if p.germ.history[ref].view.place == 'again':
                hits.append((key, at, ref))
    need(len(hits) == 1, 'rima later contact')
    key, at, ref = hits[0]
    h = p.germ.history[ref]
    need(ref in p.germ.centers[key].contacts and h.issued
         and h.motion.parents and h.motion.readings and not h.motion.compared,
         'true contact')
    got = p.germ.centers[key].contacts.pop(at)
    need(got == ref, 'contact pop')
    return lambda: p.germ.centers[key].contacts.insert(at, ref)


def run():
    base = bank()
    bank_digest = digest(base.state())
    actors = set(base.people)
    replay_list = []

    def take(encounter_kw=None, follow_kw=None):
        w = deepcopy(base)
        e = encounter(w, **(encounter_kw or {}))
        need(set(w.people) == actors, 'actors preserved')
        fw = deepcopy(w)
        f = follow(fw, **(follow_kw or {}))
        need(set(fw.people) == actors, 'actors preserved')
        replay_list.extend(replays(fw))
        return w, fw, e, f

    w_live, fw_live, e_live, f_live = take()
    need(e_live['start'] == ('18/24', '28/14'), 'live start')
    need(e_live['reply'] == ('38/4',), 'live reply')
    need(e_live['product'] == ('18/24', '28/14', '38/4'), 'live product')
    need(e_live['seen'] == ('38/4',), 'live seen')
    need(f_live['attempt'] == ('14/10',) and f_live['issued'] == ('14/10',),
         'live brief offer')
    need(f_live['reply'] == ('24/0',) and f_live['product'] == ('14/10', '24/0'),
         'live brief answer')
    need(f_live['sold'] is False and f_live['purse'] == 1800
         and f_live['house'] == 1200, 'live no sale')

    w_old, fw_old, e_old, f_old = take({'recording': 'old'})
    need(e_old['start'] == e_live['start'] and e_old['reply'] == (),
         'old playback')
    need(e_old['product'] == e_old['start'] + ('33/9',)
         and e_old['seen'] == ('33/9',), 'old tail')
    need(f_old['attempt'] == () and f_old['issued'] == (), 'old M silent')
    need(f_old['reply'] == ('14/10',) and f_old['product'] == ('14/10',),
         'old R starts')
    need(f_old['sold'] is True and f_old['purse'] == 1950
         and f_old['house'] == 1300, 'old sale')

    w_inv, fw_inv, e_inv, f_inv = take({'visible': False})
    need(e_inv['start'] == e_live['start'] and e_inv['reply'] == e_live['reply']
         and e_inv['product'] == e_live['product'], 'invisible material')
    need(e_inv['seen'] == (), 'invisible hidden')
    need(digest(w_live.people[R].state()) == digest(w_inv.people[R].state()),
         'R local state before brief')
    need(f_inv['attempt'] == () and f_inv['issued'] == () and f_inv['reply'] == ('14/10',),
         'invisible M silent R starts')
    need(f_inv['sold'] is True and f_inv['purse'] == 1950
         and f_inv['house'] == 1300, 'invisible sale')

    w_exact, fw_exact, e_exact, f_exact = take({'recording': e_live['reply']})
    need(e_exact['reply'] == (), 'exact R no answer')
    need(e_exact['start'] == e_live['start'] and e_exact['product'] == e_live['product']
         and e_exact['seen'] == e_live['seen'], 'exact material')
    need(w_live.people[M].log == w_exact.people[M].log, 'exact M log')
    need(digest(w_live.people[M].state()) == digest(w_exact.people[M].state()),
         'exact M state')
    need(f_exact == f_live, 'exact later outcome')
    need(digest(w_live.people[R].state()) != digest(w_exact.people[R].state()),
         'exact R differs')

    w_13l, fw_13l, e_13l, f_13l = take({'pair': (13, 29)})
    w_13o, fw_13o, e_13o, f_13o = take({'pair': (13, 29), 'recording': 'old'})
    need(e_13l['product'] == e_13o['product']
         and e_13l['product'][-1] == '33/9', 'unchanged product')
    need(w_13l.people[M].log == w_13o.people[M].log
         and digest(w_13l.people[M].state()) == digest(w_13o.people[M].state()),
         'unchanged M record')
    need(f_13l['attempt'] == () and f_13l['issued'] == ()
         and f_13o['attempt'] == () and f_13o['issued'] == (),
         'unchanged no M brief')

    w_saw, fw_saw, e_saw, f_saw = take({'saw': False})
    need(e_saw['practice'] == e_live['practice'] and e_saw['start'] == e_live['start']
         and e_saw['reply'] == e_live['reply'] and e_saw['product'] == e_live['product']
         and e_saw['seen'] == e_live['seen'], 'saw false material')
    need(w_saw.people[M].log == w_live.people[M].log
         and digest(w_saw.people[M].state()) == digest(w_live.people[M].state()),
         'saw false M history')
    need(digest(w_saw.people[R].state()) != digest(w_live.people[R].state()),
         'saw false R missed')
    need(f_saw['attempt'] == ('14/10',) and f_saw['issued'] == ('14/10',)
         and f_saw['reply'] == (), 'saw false offer R silent')
    need(f_saw['sold'] is False and f_saw['purse'] == 1800
         and f_saw['house'] == 1200, 'saw false no sale')
    need(fw_saw.people[M].log == fw_live.people[M].log
         and digest(fw_saw.people[M].state()) == digest(fw_live.people[M].state()),
         'saw false M through brief')

    w_live40 = deepcopy(w_live)
    f_live40 = follow(w_live40, minutes=40)
    replay_list.extend(replays(w_live40))
    need(f_live40['attempt'] == ('14/10',) and f_live40['issued'] == ('14/10',)
         and f_live40['reply'] == ('24/0',), 'minutes 40 offer answer')
    need(f_live40['sold'] is True and f_live40['purse'] == 1950
         and f_live40['house'] == 1300, 'minutes 40 sale')

    w_16l, fw_16l, e_16l, f_16l = take({'pair': (16, 26)})
    w_16o, fw_16o, e_16o, f_16o = take({'pair': (16, 26), 'recording': 'old'})
    need(e_16l['start'] == ('16/26', '26/16')
         and e_16l['reply'] == ('36/6',) and e_16o['reply'] == (),
         'shifted replies')
    need(e_16l['product'] == e_16l['start'] + ('36/6',)
         and e_16o['product'] == e_16o['start'] + ('33/9',), 'shifted products')
    need(f_16l['issued'] == ('14/10',) and f_16l['reply'] == ('24/0',)
         and f_16l['sold'] is False, 'shifted live brief')
    need(f_16o['issued'] == () and f_16o['reply'] == ('14/10',)
         and f_16o['sold'] is True, 'shifted old brief')

    w_17, fw_17, e_17, f_17 = take({'pair': (17, 25)})
    need(e_17['product'][-1] == '37/5', 'legal other tail')
    need(all(_cue(tail) == 42 for tail in ('33/9', '38/4', '37/5')),
         'conserved totals')

    cuts = {
        'notebook_witness': cut(
            w_live,
            _remove_member(lambda p, ref: p.germ.history[ref].view.place == 'notebook',
                           'notebook member'),
            follow),
        'changed_witness': cut(
            w_live,
            _remove_member(lambda p, ref: p.germ.history[ref].view.place == 'changed'
                           and bool(p.germ.history[ref].view.beside),
                           'changed seen member'),
            follow),
        'changed_exercise': cut(
            w_live,
            _remove_exercise(lambda p, ref: p.germ.history[ref].view.place == 'changed'
                             and bool(p.germ.history[ref].issued),
                             'changed exercise'),
            follow),
        'rima_again_contact': cut(w_live, _remove_r_contact, follow),
    }
    for name in ('notebook_witness', 'changed_witness', 'changed_exercise'):
        res = cuts[name]
        need(res['intact_observation'] == f_live, name + ' full')
        need(res['cut_observation']['attempt'] == ()
             and res['cut_observation']['issued'] == (), name + ' M silent')
        need(res['cut_observation']['sold'] is True
             and res['cut_observation']['purse'] == 1950
             and res['cut_observation']['house'] == 1300, name + ' sale')
        need(res['before'] == res['restored']
             and res['finish'] == res['restored_finish']
             and res['start'] != res['cut_start'], name + ' restore')
    last = cuts['rima_again_contact']
    need(last['intact_observation'] == f_live, 'contact full')
    need(last['cut_observation']['attempt'] == ('14/10',)
         and last['cut_observation']['issued'] == ('14/10',), 'contact M offers')
    need(last['cut_observation']['reply'] == (), 'contact R silent')
    need(last['cut_observation']['sold'] is False
         and last['cut_observation']['purse'] == 1800
         and last['cut_observation']['house'] == 1200, 'contact no sale')
    need(last['before'] == last['restored']
         and last['finish'] == last['restored_finish']
         and last['start'] != last['cut_start'], 'contact restore')

    replay_list.extend(replays(deepcopy(base)))
    cases = {
        'live': {'encounter': e_live, 'follow': f_live},
        'old': {'encounter': e_old, 'follow': f_old},
        'invisible': {'encounter': e_inv, 'follow': f_inv},
        'exact_playback': {'encounter': e_exact, 'follow': f_exact},
        'unchanged_live': {'encounter': e_13l, 'follow': f_13l},
        'unchanged_old': {'encounter': e_13o, 'follow': f_13o},
        'saw_false': {'encounter': e_saw, 'follow': f_saw},
        'live_minutes_40': {'encounter': e_live, 'follow': f_live40},
        'shifted_live': {'encounter': e_16l, 'follow': f_16l},
        'shifted_old': {'encounter': e_16o, 'follow': f_16o},
        'legal_other': {'encounter': e_17, 'follow': f_17},
    }
    return dict(cases=cases, cuts=cuts, replays=replay_list, bank_digest=bank_digest)
