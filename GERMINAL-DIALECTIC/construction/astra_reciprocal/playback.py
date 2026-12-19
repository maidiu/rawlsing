from copy import deepcopy
import hashlib
import json

from cases import arm, replay, need
from checks import fork
from fixture import view
from germ import fixed
from instrument import passage
from studio import (training, decide, OLDER, YOUNG, T2, PASS, KEEP,
                    VARIED, SOFT, PUBLIC)


def _log_hash(w):
    raw = json.dumps(w.people[OLDER].log, sort_keys=True, separators=(',', ':'),
                     ensure_ascii=False, allow_nan=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def _state_hashes(w, pairs):
    by_name = dict(zip(w.people, pairs))
    return {name: by_name[name][0] for name in (OLDER, YOUNG)}


def run():
    w1, s1, d1, p1 = arm('Mary')
    reversed_strokes = ('D', 'D1', 'D10', 'D101', 'D1010')
    w2, s2, d2, p2 = arm('Mary', passage_args={
        'exercise': False, 'playback': s1['independent']})
    w3, s3, d3, p3 = arm('Mary', passage_args={
        'exercise': False, 'playback': reversed_strokes})

    need(s1['independent'] == ('D', 'D0', 'D01', 'D010', 'D0101'),
         'actual independent row')
    need(bool(s1['independent']) and s2['independent'] == ()
         and s3['independent'] == (), 'first independent only')
    need(s2['heard'] == s1['heard'] == s1['independent'], 'same full row heard')
    need(s3['heard'] == reversed_strokes
         and len(s3['heard']) == len(s1['independent']), 'reversed strokes')
    need(all(s2[k] == s1[k] for k in ('skill', 'offer', 'extension', 'product')),
         'shared passage same')
    need(w1.people[OLDER].log == w2.people[OLDER].log, 'older log identical')

    r1, r2, r3 = replay(w1), replay(w2), replay(w3)
    hs = [_state_hashes(w, r) for w, r in ((w1, r1), (w2, r2), (w3, r3))]
    need(hs[0][OLDER] == hs[1][OLDER], 'older state identical')
    need(len({h[YOUNG] for h in hs}) == 3, 'younger states differ')
    need(d1 == d2, 'decision identical')
    need(d1['holder'] == YOUNG and d2['holder'] == YOUNG
         and bool(d1['solo']) and d2['solo'] == d1['solo'],
         'key transfer and younger plays later')
    need(d3['attempted'] == () and d3['issued'] == ()
         and d3['options'] == d1['options'] and set(d3['contenders']) == {(PASS,), (KEEP,)}
         and d3['holder'] == OLDER and d3['purse'] == 40
         and d3['minutes'] == 60 and d3['solo'] == (), 'tied no issued control')

    observations = {
        'natural': {'passage': s1, 'decision': d1, 'older_log_hash': _log_hash(w1)},
        'playback': {'passage': s2, 'decision': d2, 'older_log_hash': _log_hash(w2)},
        'reversed': {'passage': s3, 'decision': d3, 'older_log_hash': _log_hash(w3)},
        'older_log_equal': w1.people[OLDER].log == w2.people[OLDER].log,
    }
    hashes = {
        'older_state': [h[OLDER] for h in hs],
        'younger_state': [h[YOUNG] for h in hs],
        'older_log': [_log_hash(w) for w in (w1, w2, w3)],
    }
    return dict(observations=observations, hashes=hashes,
                replays=r1 + r2 + r3)


def _remove_second_contact(suffix):
    def remove(world):
        p = world.people[OLDER]
        hits = []
        for key, center in p.germ.centers.items():
            for path, refs in p.germ.openings(center):
                if fixed(path) == suffix:
                    hits.extend((key, ref) for ref in refs
                                if ref in center.contacts)
        need(len(hits) == 2, 'opening contacts')
        (key, ref), = [(k, i) for k, i in hits
                       if p.germ.history[p.germ.history[i].motion.parents[0]].view.handles is None]
        center = p.germ.centers[key]
        at = center.contacts.index(ref)
        center.contacts.pop(at)
        return key, at, ref
    return remove


def _restore_contact(world, saved):
    key, at, ref = saved
    world.people[OLDER].germ.centers[key].contacts.insert(at, ref)


def conflict():
    w = training('Rina', collective=True)
    passage(w)
    base = decide(deepcopy(w))
    need(base['attempted'] == () and base['issued'] == (), 'base no action')
    need(set(base['contenders']) == {(PASS,), (KEEP,)}, 'base both live')
    need(set(base['options']) == {(PASS,), (KEEP,)}, 'base both remembered')

    cuts = {}
    for name, suffix in (('varied_contact', VARIED), ('soft_contact', SOFT)):
        result = fork(w, _remove_second_contact(suffix), _restore_contact, decide)
        need(result['whole'] == base, name + ' baseline observation')
        need(result['cut']['options'] == base['options'],
             name + ' remembered options')
        need(result['before'] == result['reassembled']
             and result['after'] == result['restored']
             and result['before'] != result['broken']
             and result['changed'] != result['after'], name + ' restored hashes')
        cuts[name] = result
    need(cuts['varied_contact']['before'] == cuts['soft_contact']['before'],
         'same baseline hash')

    varied = cuts['varied_contact']['cut']
    need(varied['attempted'] == (PASS,) and varied['issued'] == (PASS,)
         and varied['options'] == base['options']
         and varied['contenders'] == ((PASS,),)
         and varied['holder'] == YOUNG and varied['purse'] == 10
         and varied['minutes'] == 0 and bool(varied['solo'])
         and varied['retained'] == (), 'varied cut PASS')
    soft = cuts['soft_contact']['cut']
    need(soft['attempted'] == (KEEP,) and soft['issued'] == (KEEP,)
         and soft['options'] == base['options']
         and soft['contenders'] == ((KEEP,),)
         and soft['holder'] == OLDER and soft['purse'] == 30
         and soft['minutes'] == 0 and soft['solo'] == ()
         and bool(soft['retained']), 'soft cut KEEP')

    wo, so, do, po = arm('Mary')
    wr = training('Mary')
    wr.step(OLDER, view('play', 'rehearsal', pulse=(PASS,),
                        handles=(PASS,), milieu=('room',)), write=PUBLIC)
    answer = wr.step(T2, view('play', 'rehearsal', milieu=('room',)),
                     read=PUBLIC, write=PUBLIC)
    need(answer.issued == (PASS,) + VARIED, 'rehearsal answer')
    heard = wr.step(OLDER, view('play', 'rehearsal', milieu=('room',)),
                    read=PUBLIC)
    need(heard.issued == VARIED, 'rehearsal older')
    wr.advance(1)
    sr = passage(wr)
    dr = decide(wr)
    need(sr == so, 'rehearsal summary')
    need(dr == do, 'rehearsal decision')

    rehearsal = {
        'ordinary': {'passage': so, 'decision': do},
        'rehearsal': {'answer': answer.issued, 'heard': heard.issued,
                      'passage': sr, 'decision': dr},
        'same_summary': sr == so,
        'same_decision': dr == do,
    }
    replays = replay(wo) + replay(wr) + replay(w)
    return dict(cuts=cuts, replays=replays, rehearsal=rehearsal)
