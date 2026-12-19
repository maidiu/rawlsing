import return_to_work

from copy import deepcopy
from germ import digest
from passage import M, R
from support import cut, need, replays
from surgery import pop_cloth_contact


def _graph(w):
    p = w.people[M]
    return next(c for c in p.germ.centers.values()
                if any(p.germ.history[i].view.place == 'notebook' for i in c.members))


def _drop_last_secondary(w):
    c = _graph(w)
    i = max(j for j, ref in enumerate(c.members) if ref not in c.exercise)
    ref = c.members.pop(i)
    need(w.people[M].germ.history[ref].view.place == 'notebook', 'later witness')
    return lambda: c.members.insert(i, ref)


def _drop_extension(w):
    c, p = _graph(w), w.people[M]
    ref = p.germ.history[c.members[-1]].motion.parents[0]
    i = c.members.index(ref)
    c.members.pop(i)
    return lambda: c.members.insert(i, ref)


def run():
    specs = (('full', {}), ('witness_false', {'witness': False}),
             ('joint_false', {'joint': False}), ('task_14_10', {'task': (14, 10)}))
    bases = {}
    for name, kwargs in specs:
        w, obs = return_to_work.continuation(**kwargs)
        bases[name] = (w, obs)
    obs = {name: base[1] for name, base in bases.items()}
    for name in ('full', 'witness_false', 'joint_false'):
        need(obs[name]['calculation'] == (51, 8), 'rima calculation ' + name)
    need(obs['task_14_10']['calculation'] == (24, 6), 'shorter rima calculation')
    need(obs['full']['product'] == obs['witness_false']['product']
         == obs['joint_false']['product'], 'identical product')
    need(obs['full']['movement'] == obs['full']['product']
         == obs['joint_false']['movement'], 'visible joint=False movement')
    need(obs['witness_false']['movement'] == (), 'unwitnessed movement')
    hashes = {name: digest(bases[name][0].people[R].state())
              for name in ('full', 'witness_false', 'joint_false')}
    need(len(set(hashes.values())) == 1, 'rima local state')
    need(obs['task_14_10']['product'] != obs['full']['product']
         and obs['task_14_10']['through'] == (), 'shorter passage coverage')

    runs, worlds = {}, {}
    for name in ('full', 'witness_false', 'joint_false', 'task_14_10'):
        w = deepcopy(bases[name][0])
        runs[name] = return_to_work.subsequent(w)
        worlds[name] = w
    w40 = deepcopy(bases['full'][0])
    run40 = return_to_work.subsequent(w40, 40)
    worlds['full_40'] = w40

    full = runs['full']
    need(full['attempt'] == ('5',) and full['issued'] == ('5',)
         and full['sold'] is False and full['purse'] == 1800
         and full['house'] == 1200, 'full first mark')
    for name in ('witness_false', 'joint_false', 'task_14_10'):
        r = runs[name]
        need(r['attempt'] == () and r['issued'] == (), 'no first mark ' + name)
        need(r['sold'] is True and r['purse'] == 1950 and r['house'] == 1300,
             'sale after missed observation ' + name)
    need(run40['attempt'] == ('5',) and run40['issued'] == ('5',)
         and run40['sold'] is True and run40['purse'] == 1950
         and run40['house'] == 1300, 'longer attempt and sale')

    follow = lambda arm: return_to_work.subsequent(arm)
    cuts = {
        'last_secondary_receipt': cut(bases['full'][0], _drop_last_secondary, follow),
        'witnessed_extension': cut(bases['full'][0], _drop_extension, follow),
        'cloth_contact': cut(bases['full'][0], pop_cloth_contact, follow),
    }
    for name, item in cuts.items():
        a, b = item['intact_observation'], item['cut_observation']
        need(a['attempt'] == ('5',) and a['issued'] == ('5',),
             'cut full start ' + name)
        need(b['attempt'] == () and b['issued'] == (), 'cut silence ' + name)
        need(a['sold'] is False and b['sold'] is True
             and a['purse'] == 1800 and a['house'] == 1200
             and b['purse'] == 1950 and b['house'] == 1300,
             'cut changed sale ' + name)

    replay_list = []
    for name in ('full', 'witness_false', 'joint_false', 'task_14_10', 'full_40'):
        replay_list.extend(replays(worlds[name]))

    observations = {name: dict(continuation=bases[name][1], subsequent=runs[name])
                    for name in ('full', 'witness_false', 'joint_false', 'task_14_10')}
    observations['full_40'] = dict(continuation=bases['full'][1], subsequent=run40)
    return dict(observations=observations, cuts=cuts,
                replays=replay_list, rima_states=hashes)
