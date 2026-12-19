"""Remove retained parts and compare exchanges and later acts."""
import encounters
from support import cut, need

M, R = encounters.M, encounters.R


def _drop(actor, collection, matches):
    def remove(w):
        g = w.people[actor].germ
        hits = [(items, index) for c in g.centers.values()
                for items in (getattr(c, collection),)
                for index, ref in enumerate(items) if matches(g.history[ref])]
        need(len(hits) == 1, 'unique ' + collection + ' entry')
        items, index = hits[0]
        ref = items.pop(index)
        return lambda: items.insert(index, ref)
    return remove


def surgeries():
    cuts = {}

    w = encounters.prepare()
    contact = _drop(R, "contacts", lambda r: r.view.place == "outside-1")
    outside = cut(w, contact,
                  lambda h: encounters.exchange(h, 'first'))
    need(outside['intact_observation']['reply'] == ('33/9',),
         'first intact reply')
    need(outside['cut_observation']['reply'] == ('38/4',),
         'first cut reply')
    cuts['r_outside_contact'] = outside

    first = encounters.exchange(w, 'first')
    seen = cut(w, _drop(M, 'members', lambda r: r.ref == first['at']),
               lambda h: encounters.exchange(h, 'second'))
    intact = seen['intact_observation']
    removed = seen['cut_observation']
    need(intact['attempt'] == ('39/3',) and intact['issued'] == ('39/3',),
         'second intact M move')
    need(removed['attempt'] == () and removed['issued'] == (),
         'second cut M silent')
    need(removed['reply'] == intact['reply'], 'second R reply preserved')
    cuts['m_seeing_reply'] = seen

    second = encounters.exchange(w, 'second')
    exercise = _drop(M, 'exercise', lambda r: r.ref == second['at'])
    alone_cut = cut(w, exercise, encounters.alone)
    need(alone_cut['intact_observation']['answer'] == (25, 6),
         'alone intact answer')
    need(alone_cut['cut_observation']['answer'] is None, 'alone cut answer')
    cuts['m_exercise_alone'] = alone_cut

    follow_cut = cut(w, exercise, encounters.follow)
    intact = follow_cut['intact_observation']
    removed = follow_cut['cut_observation']
    need(intact['attempt'] == ('14/10', '19/5')
         and intact['issued'] == ('14/10', '19/5'),
         'follow intact M begins')
    need(removed['attempt'] == () and removed['issued'] == (),
         'follow cut M silent')
    need(removed['reply'] == ('14/10',), 'follow cut R still acts')
    cuts['m_exercise_follow'] = follow_cut

    need(len(cuts) == 4, 'four cuts')
    return cuts
