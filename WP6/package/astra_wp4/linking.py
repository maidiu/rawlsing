"""Projections over earned supports. Scores are never inputs to selection."""
from fractions import Fraction
from itertools import combinations
from .forms import consequence


def relation(g,views):
    earned=[o for v in views for o in g.openings(v) if o.proved]
    for a,b in combinations(earned,2):
        if a.rule.place==b.rule.place:
            continue
        x,y=(g.history[o.proved[-1]] for o in (a,b))
        overlap=tuple(sorted(set(x.view.matter+x.view.milieu)&set(y.view.matter+y.view.milieu)))
        same=a.rule.dependence()==b.rule.dependence()
        yield (x.ref,y.ref),overlap,same,consequence(x),consequence(y)


def compare(g,views,held):
    rows=tuple(relation(g,views))
    linked=tuple(r for r in rows if r[2])
    predictions={i:z for p,_,_,x,y in linked for i,z in zip(p,(x,y))}
    actual=[v==held[i] for i,v in predictions.items() if i in held]
    return (rows,Fraction(sum(x==y for p,_,_,x,y in linked),len(linked)) if linked else None,
            Fraction(sum(actual),len(actual)) if actual else None)
