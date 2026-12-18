from dataclasses import replace
from pathlib import Path
import json

from germ import View

data = json.loads(Path(__file__).with_name('material.json').read_bytes())
A, B, C, D, N, S = 'Salma', 'Noor', 'Rana', 'Jad', 'Rima', 'Sami'
F, G, H = [tuple(s.split()) for s in data['cores']]


def view(name='play', place='desk', **options):
    row = data[name]
    v = View(tuple(row['x']), tuple(row['y']), tuple(row['milieu']), place)
    return replace(v, **options)


def prior(w, name, place='old', core=F, mode=0, compare=False, stop=3, load=0):
    # Public remnants from before this encounter. Preserve the same input
    # and exertion in the beside condition. Only its local derivation changes.
    a = (data['onsets'][0],)
    w.step(name, view(place=place, pulse=a))
    out = []
    for i, surface in enumerate(('brass', 'play', 'play')[:stop]):
        edge = (a, core[:1], core[:2])[i]
        forms = (edge+core+edge, core+edge, core[:1]+edge+core[1:])
        v = view(surface, place+str(i) if compare else place, matter=forms[mode], beside=edge)
        out.append(w.step(name, v, load=load if i < 2 else 0))
    return out


def center(w, name):
    return next(iter(w.people[name].germ.centers.values()))


def pair(w, actor, other, first=0, end=9, gap=None, surface='play', onset=None):
    out = []
    for i in range(first, end):
        if i == 3 and gap:
            gap(w)
        who, source = (actor, other) if i%2 == 0 else (other, actor)
        pulse = (onset or data['onsets'][1],) if i == 0 else ()
        r = w.step(who, view(surface, 'room', pulse=pulse),
                   read=source if i else None, write=who, busy=i==5)
        if i == 5:
            w.advance(1)
        out.append(r.issued)
    return out
