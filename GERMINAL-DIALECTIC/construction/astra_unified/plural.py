from copy import deepcopy
from checks import check, cold, fork
from fixture import A, B, F, G, N, center, prior, view
from germ import digest
from world import World


def concurrent():
    w = World(A, B, N)
    prior(w, A)
    prior(w, B, core=G)
    made = []
    for i in range(4):
        row = []
        for who,site,mark in [(A,'left','a'),(B,'right','b')]:
            v = view(place=site, milieu=(mark,), pulse=() if i else ('zu',))
            a = w.step(N, v, read=site if i else None, write='mine')
            row.append(a.issued)
            if i < 3:
                w.step(who, view(), read='mine', write=site)
        made.append(row)
    check(made[-1] == [F,G], 'interleaving')
    def meet(s, mark='c'):
        v = view(place='next', milieu=(mark,), matter=('oh',))
        return s.step(N,v).issued
    left, right = [meet(deepcopy(w), cue) for cue in ('a','b')]
    check(left == ('oh',)+F+('oh',) and right == ('oh',)+G+('oh',), 'distinction')

    def remove(s):
        c = center(s,N)
        original = c.contacts[:]
        c.contacts[:] = [i for i in original if s.people[N].germ.history[i].view.milieu == ('a',)]
        return original
    clash = fork(w, remove, lambda s,t:setattr(center(s,N),'contacts',t), meet)
    check(clash['whole'] == ('oh',) and clash['cut'] == left, 'common action')
    meet(w)
    packet = w.people[N].packet()
    sources = {tuple(a['marks']):a['ref'] for a in packet['sources']}
    take = [[sources[x],0,1] for x in (F,('oh',),G)]
    proposal = dict(packet=digest(packet), take=take)
    result = w.step(N, view(place='private'), proposal=proposal)
    check(result.issued == F[:1]+('oh',)+G[:1], 'composition')
    return dict(steps=made, left=left, right=right, clash=clash,
                proposal=proposal, new=result.issued, replay=cold(w))
