"""Reciprocal practice, current controls and reversible cuts on the instrument."""
import json
from reciprocal import Participant
from germ import digest
from checks import fork
from studio import training, decide, OLDER, YOUNG, PASS, KEEP, BOTH
from instrument import passage


def need(value, label):
    if not value:
        raise ValueError(label)


def replay(world):
    pairs = []
    for p in world.people.values():
        cold = Participant.replay(json.loads(json.dumps(p.log)))
        live, other = (json.loads(json.dumps(x.state())) for x in (p, cold))
        need(live == other and digest(p.state()) == digest(cold.state()), 'replay')
        pairs.append([digest(p.state()), digest(cold.state())])
    return pairs


def observation(d):
    return {k: d[k] for k in ('attempted', 'issued', 'options', 'contenders',
                              'holder', 'purse', 'minutes', 'solo', 'retained')}


def both_live(rows):
    return all((control,) in rows for control in BOTH)


def arm(life='Mary', reverse=False, collective=False, passage_args=None,
        decide_args=None):
    w = training(life=life, reverse=reverse, collective=collective)
    s = passage(w, **(passage_args or {}))
    prior = digest(w.state())
    return w, s, decide(w, **(decide_args or {})), prior


def cut_ref(base, ref, field):
    def remove(world):
        p, saved = world.people[OLDER], []
        for key, center in p.germ.centers.items():
            seq = getattr(center, field)
            if ref in seq:
                at = seq.index(ref)
                saved.append((key, field, at, seq.pop(at)))
        need(saved, 'missing cut ref')
        return saved

    def restore(world, saved):
        p = world.people[OLDER]
        for key, field, at, value in saved:
            getattr(p.germ.centers[key], field).insert(at, value)
    return fork(base, remove, restore, lambda world: observation(decide(world)))


def drop_funds(world):
    old = world.ledger['purse']
    world.ledger['purse'] = 0
    return old


def put_funds(world, old):
    world.ledger['purse'] = old


def run():
    replays, cases, probes, base_worlds = [], {}, {}, {}
    for life in ('Mary', 'Rina'):
        w, s, d, prior = arm(life)
        replays += replay(w)
        cases[life] = dict(summary=s, decide=observation(d))
        base_worlds[life] = w
        if life == 'Mary':
            mw, ms, md, mpre = w, s, d, prior
        else:
            rw, rs, rd, rpre = w, s, d, prior
    need(all(ms[k] and rs[k] for k in ('skill', 'offer', 'extension', 'product',
                                       'independent', 'heard')), 'actual passages')
    need(ms == rs, 'shared actual passage')
    need(mw.people[YOUNG].log[:-1] == rw.people[YOUNG].log
         and mw.people[OLDER].log[-1]['view'] == rw.people[OLDER].log[-2]['view'],
         'same younger history and adult occasion before settlement')
    need(ms['product'] and ms['independent'] and ms['heard'], 'actual hearing')
    need(md['options'] == rd['options'] and both_live(md['options'])
         and both_live(rd['options']), 'current controls')
    need(md['issued'] == (PASS,) and rd['issued'] == (KEEP,)
         and md['issued'] != rd['issued'], 'different issued')
    need(md['attempted'] == md['issued'] and rd['attempted'] == rd['issued'],
         'attempted action')
    need(md['contenders'] == ((PASS,),) and rd['contenders'] == ((KEEP,),),
         'actual contenders')
    need(md['holder'] == YOUNG and rd['holder'] == OLDER, 'holder resolution')
    need(md['solo'] and not md['retained'] and rd['retained'] and not rd['solo'],
         'solo and retained')
    need(md['purse'] == 10 and rd['purse'] == 30, 'Mary 10 Rina 30')
    need(md['minutes'] == 0 and rd['minutes'] == 0, 'time exhausted')
    need(mw.early_ledger['purse'] == 40 and mw.early_ledger['minutes'] == 90
         and rw.early_ledger['purse'] == 5 and rw.early_ledger['minutes'] == 75,
         'early funds and duration')
    need([r['score'] for r in mw.early_ledger['arrangements']]
         == [['ring', 'ring'], ['light', 'heavy']]
         and [r['score'] for r in rw.early_ledger['arrangements']]
         == [['light', 'heavy'], ['ring', 'ring']], 'literal scores')
    need([r['control'] for r in mw.early_ledger['arrangements']]
         == [KEEP, PASS], 'historical control order')

    def skeleton(w):
        e = w.early_ledger
        return (e['purse'], e['minutes'],
                [(r['control'], r['custody'], r['start'], r['minutes'], r['fee'],
                  r['access']) for r in e['arrangements'][:2]],
                [(c['control'], c['teacher']) for c in e['custody'][:2]])

    for life, base in (('Mary', (ms, md)), ('Rina', (rs, rd))):
        base_w = base_worlds[life]
        for mode in ('reverse', 'collective'):
            w, s, d, prior = arm(life, **{mode: True})
            replays += replay(w)
            cases[life + '_' + mode] = dict(summary=s, decide=observation(d), prior=prior)
            need(s == base[0], mode + ' summary')
            if mode == 'reverse':
                need(d['issued'] != base[1]['issued']
                     and d['issued'] in ((PASS,), (KEEP,)), 'reverse action')
                need(d['holder'] != base[1]['holder']
                     and bool(d['solo']) != bool(base[1]['solo'])
                     and bool(d['retained']) != bool(base[1]['retained']),
                     'reverse resolution')
                need(skeleton(w) == skeleton(base_w), 'reverse fees times control')
                need([r['score'] for r in w.early_ledger['arrangements']]
                     == [r['score'] for r in base_w.early_ledger['arrangements']][::-1],
                     'reverse score access')
            else:
                e, be = w.early_ledger, base_w.early_ledger
                need(w.people[OLDER].log[:8] == base_w.people[OLDER].log[:8],
                     'original two sessions retained in the participant')
                need(e['arrangements'][:2] == be['arrangements']
                     and e['custody'][:2] == be['custody'],
                     'earlier histories unchanged')
                need(e['purse'] == be['purse'] and e['minutes'] == be['minutes'] + 45
                     and len(e['arrangements']) == 3 and len(e['custody']) == 3,
                     'collective funds duration log')
                third = e['arrangements'][2]
                need(third['control'] == PASS and third['score'] == ['soft', 'accent']
                     and third['fee'] == 0 and third['minutes'] == 45
                     and third['start'] == 18 and third['arrangement'] == PASS
                     and third['custody'] == 'rota member' and third['access'] is True,
                     'third session')
                need(len(w.people) == len(base_w.people) + 1
                     and all(isinstance(x, Participant) for x in w.people.values()),
                     'extra teacher participant')
                need(e['custody'][2] == {'control': PASS, 'teacher': 'third',
                                         'suffix': ['soft', 'accent']},
                     'third custody')
                need(both_live(d['options']), 'collective controls')
                if life == 'Mary':
                    need(d['issued'] == (PASS,) and d['attempted'] == (PASS,)
                         and d['holder'] == YOUNG and d['purse'] == 10
                         and d['minutes'] == 0 and d['solo'] and not d['retained']
                         and d['contenders'] == ((PASS,),), 'collective Mary PASS')
                else:
                    need(d['issued'] == () and d['attempted'] == ()
                         and both_live(d['contenders']) and d['holder'] == OLDER
                         and d['purse'] == 40 and d['minutes'] == 60
                         and not d['solo'] and not d['retained'],
                         'collective Rina unresolved tie')
        w, s, d, prior = arm(life, passage_args={'repeat': True})
        replays += replay(w)
        cases[life + '_repeat'] = dict(summary=s, decide=observation(d))
        need(len(s['product']) == len(base[0]['product'])
             and len(s['independent']) == len(base[0]['independent'])
             and s['product'] != base[0]['product'], 'repeated form width')
        need(d['issued'] != base[1]['issued']
             and d['issued'] in ((PASS,), (KEEP,)), 'repeat reverses action')

    def probe(label, passage_args=None, decide_args=None, same_prior=False):
        w, s, d, prior = arm('Mary', passage_args=passage_args,
                             decide_args=decide_args)
        replays.extend(replay(w))
        if same_prior:
            need(prior == mpre, label + ' same prior')
        probes[label] = dict(summary=s, decide=observation(d), prior=prior)
        return s, d

    sj, dj = probe('no_shared_witness', passage_args={'joint': False})
    need(sj == ms and dj['issued'] == () and dj['attempted'] == ()
         and both_live(dj['options']) and both_live(dj['contenders'])
         and dj['holder'] == OLDER and dj['purse'] > md['purse']
         and dj['minutes'] > md['minutes'] and not dj['solo'] and not dj['retained'],
         'no shared witness')
    sw, dw = probe('no_independent_witness', passage_args={'witness': False})
    need(sw == ms and sw['product'] == ms['product'] and sw['heard'] == ms['heard']
         and dw['issued'] == () and dw['attempted'] == ()
         and both_live(dw['options']) and both_live(dw['contenders'])
         and not dw['solo'] and not dw['retained'], 'no independent witness')
    se, de = probe('no_independent_exercise', passage_args={'exercise': False})
    need(se['independent'] == () and se['heard'] == ()
         and se['skill'] == ms['skill'] and se['product'] == ms['product']
         and de['issued'] == () and de['attempted'] == ()
         and both_live(de['options']) and both_live(de['contenders'])
         and not de['solo'] and not de['retained'], 'no independent exercise')
    sc, dc = probe('mismatched_cue', passage_args={'company': 'cough'})
    need(sc == ms and dc['issued'] == () and dc['attempted'] == ()
         and both_live(dc['options']) and both_live(dc['contenders'])
         and not dc['solo'] and not dc['retained'], 'mismatched cue')
    sa, da = probe('absent_later', decide_args={'absent': True}, same_prior=True)
    need(sa == ms and da['attempted'] == md['attempted']
         and da['issued'] == md['issued'] and da['options'] == md['options']
         and da['holder'] == md['holder'] and da['contenders'] == md['contenders']
         and not da['solo'] and not da['retained'] and da['solo'] != md['solo'],
         'absent later')
    sf, df = probe('insufficient_funds', decide_args={'funds': 0}, same_prior=True)
    need(sf == ms and df['attempted'] == md['attempted']
         and df['issued'] == md['issued'], 'insufficient attempted unchanged')
    need(df['options'] == md['options'] and df['contenders'] == md['contenders']
         and df['holder'] == OLDER and df['purse'] == 0
         and df['minutes'] > md['minutes'] and df['solo'] == ()
         and df['retained'] == () and df['solo'] != md['solo'],
         'insufficient resolution')

    wp, sp, dp, pp = arm('Mary', decide_args={'funds': 10})
    replays += replay(wp)
    probes['funds_ten_pass'] = dict(summary=sp, decide=observation(dp), prior=pp)
    wk, sk, dk, pk = arm('Mary', reverse=True, decide_args={'funds': 10})
    replays += replay(wk)
    probes['funds_ten_keep'] = dict(summary=sk, decide=observation(dk), prior=pk)
    need(pp == mpre and dp['attempted'] == (PASS,) and dp['issued'] == (PASS,)
         and dp['holder'] == OLDER and dp['purse'] == 10 and dp['minutes'] == 60
         and not dp['solo'] and not dp['retained'], 'funds 10 PASS insufficient')
    need(pk == cases['Mary_reverse']['prior']
         and dk['attempted'] == (KEEP,) and dk['issued'] == (KEEP,)
         and dk['holder'] == OLDER and dk['purse'] == 0 and dk['minutes'] == 0
         and not dk['solo'] and dk['retained'], 'funds 10 KEEP sufficient')

    base = training(life='Mary')
    passage(base)
    need(digest(base.state()) == mpre, 'cut prior')
    replays += replay(base)
    older = base.people[OLDER]
    q = older.germ.history[max(older.germ.history)]
    prev = older.germ.history[q.motion.parents[0]]
    orig = older.germ.history[prev.motion.parents[0]]
    cuts = {}
    for name, ref, field in (('earlier_witness', prev.ref, 'members'),
                             ('later_hearing', q.ref, 'members'),
                             ('actual_exercise', orig.ref, 'exercise')):
        res = cut_ref(base, ref, field)
        need(res['whole'] == observation(md)
             and res['whole']['issued'] == (PASS,), name + ' whole choice')
        need(res['cut']['issued'] == () and res['cut']['attempted'] == ()
             and res['cut']['options'] == res['whole']['options']
             and both_live(res['cut']['contenders'])
             and not res['cut']['solo'] and not res['cut']['retained'],
             name + ' neutral choice')
        need(res['before'] != res['broken']
             and res['before'] == res['reassembled']
             and res['after'] == res['restored']
             and res['changed'] != res['after']
             and res['whole'] != res['cut'], name + ' restored difference')
        cuts[name] = res
    funds = fork(base, drop_funds, put_funds,
                 lambda world: observation(decide(world)))
    need(funds['whole'] == observation(md), 'funds whole choice')
    need(funds['cut']['attempted'] == funds['whole']['attempted']
         and funds['cut']['issued'] == funds['whole']['issued']
         and funds['cut']['holder'] == OLDER and funds['cut']['purse'] == 0
         and funds['cut']['minutes'] > funds['whole']['minutes']
         and not funds['cut']['solo'] and not funds['cut']['retained']
         and funds['cut'] != funds['whole'], 'funds cut resolution')
    need(funds['before'] != funds['broken']
         and funds['before'] == funds['reassembled']
         and funds['after'] == funds['restored'], 'funds restored')
    cuts['funds'] = funds
    return json.loads(json.dumps(dict(cases=cases, probes=probes, cuts=cuts,
                                      replays=replays), ensure_ascii=False))
