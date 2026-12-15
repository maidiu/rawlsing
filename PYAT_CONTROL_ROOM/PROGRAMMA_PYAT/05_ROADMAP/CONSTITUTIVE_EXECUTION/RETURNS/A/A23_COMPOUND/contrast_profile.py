"""C25: directional, common-support contrast profile; no causal attribution.

Uses existing mastra.rivals._denominators, predict.cells and families.separate.
A finite profile is a new decision, not a new statistical or law solver.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import lcm, prod


@dataclass(frozen=True)
class Standard:
    name: str
    weights: tuple


@dataclass(frozen=True)
class Profile:
    generator: tuple
    event: object
    counts: tuple  # stratum, outside n, inside n
    excluded: tuple
    standards: tuple[Standard, ...]

    def __post_init__(self):
        if (not self.generator or len(dict(self.generator)) != len(self.generator)
                or not self.counts or len({v for v,_,_ in self.counts}) != len(self.counts)
                or any(type(n) is not int or n < 0 for _,o,i in self.counts for n in (o,i))
                or not all(sum(c[j] for c in self.counts) for j in (1,2))):
            raise ValueError('invalid measured denominators')
        outside = dict(self.excluded)
        if (len(outside) != len(self.excluded) or not all(outside.values())
                or not outside.keys() <= {v for v,_,_ in self.counts}):
            raise ValueError('invalid excluded stratum')
        if (not self.standards or len({s.name for s in self.standards}) != len(self.standards)):
            raise ValueError('explicit distinct standardizations required')
        comparable = set(self.common)
        if not comparable:
            raise ValueError('no common support')
        for s in self.standards:
            w = dict(s.weights)
            if (not s.name or len(w)!=len(s.weights) or w.keys()!=comparable
                    or any(type(x) is not F or x < 0 for x in w.values()) or sum(w.values())!=1):
                raise ValueError('unqualified common-support weighting')

    @property
    def common(self):
        excluded = dict(self.excluded)
        return tuple(v for v,o,i in self.counts if o and i and v not in excluded)

    @property
    def labels(self):
        return (('pooled',None), *(('within',v) for v in self.common),
                *(('standard',s.name) for s in self.standards))

    def terms(self, table):
        """Integer linear crossproducts, exact for concrete and symbolic tables.

        Table axes are generator order, outcome, then lens. Denominators are
        pinned by a measured position x lens margin; never assume population.
        """
        g = tuple(v for _,v in self.generator)
        terms = {v:[0,0] for v,_,_ in self.counts}
        for c,n in table.items():
            if c[-2] == self.event:
                terms[c[-1]][int(c[:-2] == g)] += n
        o = sum(r[1] for r in self.counts)
        i = sum(r[2] for r in self.counts)
        pooled = sum(t[1] for t in terms.values())*o - sum(t[0] for t in terms.values())*i
        cross = {v:terms[v][1]*o-terms[v][0]*i for v,o,i in self.counts if v in self.common}
        denominators = {v:o*i for v,o,i in self.counts if v in self.common}
        def standard(s):
            coeff = {v:w/denominators[v] for v,w in s.weights}
            scale = lcm(*(w.denominator for w in coeff.values()))
            return sum(cross[v]*int(w*scale) for v,w in coeff.items())
        return (pooled,*(cross[v] for v in self.common),*(standard(s) for s in self.standards))

    def concrete(self, table):
        # Guard the measured margin for concrete evidence or witness replay.
        g = tuple(v for _,v in self.generator)
        seen = {v:[0,0] for v,_,_ in self.counts}
        for c,n in table.items():
            if (len(c)!=len(g)+2 or type(n) is not int or n<0 or c[-1] not in seen):
                raise ValueError('invalid concrete count table')
            seen[c[-1]][int(c[:-2]==g)] += n
        if any(seen[v]!=[o,i] for v,o,i in self.counts):
            raise ValueError('changed measured position margin')
        return tuple((v>0)-(v<0) for v in self.terms(table))

    def decision_vector(self, table):
        import z3 as z
        digits = tuple(z.If(v>0,2,z.If(v<0,0,1)) for v in self.terms(table))
        # Keep the joint code: component results do not form independent laws.
        return (sum(3**j*v for j,v in enumerate(digits)), *digits)

    def code(self, table):
        return self.decision_vector(table)[0]


def discriminate(study, lens, generator, target, event, *, standards, offers,
                 package_budget=None, cell_budget=65536):
    """Read a directional rival beyond a pooled binary residual test.

    Complete retained measurements may be returned as observed profiles.
    A family witness remains a witness; a nominated offer is not an issuance.
    Institutional lens access is deliberately separate and not inferred.
    """
    from mastra.rivals import _denominators
    from mastra.families import Held, separate_each
    from mastra.predict import cells
    generator, standards = tuple(generator), tuple(standards)
    if not all((lens.referent,lens.period,lens.warrant)):
        raise Held('unqualified lens')
    basis,domains,bounds = study.evidence()
    focus = (*(a for a,_ in generator),target,lens.axis)
    study._roles(focus)
    if (len(set(focus))!=len(focus) or not set(dict(generator))<=set(study.positions)
            or any(a not in domains or v not in domains[a] for a,v in generator)
            or target not in domains or event not in domains[target] or lens.axis not in domains):
        raise Held('unbound contrast')
    margin_axes = (*tuple(a for a,_ in generator),lens.axis)
    margin = next((x for x in study.panels.values() if set(margin_axes)<=set(x.axes)),None)
    if margin is None or study._read(margin.axes)['answer'].ref!=margin.receipt.ref:
        raise Held('missing or changed position x lens observation')
    counts = _denominators(study,generator,lens,domains[lens.axis])
    if counts is None:
        raise Held('position x lens joint required before fixed-denominator inquiry')
    p = Profile(generator,event,counts,lens.excluded,standards)
    outside = tuple((v,o,i,dict(lens.excluded).get(v,'NO_COMMON_SUPPORT'))
                    for v,o,i in counts if v not in p.common and o+i)
    offer = tuple(dict.fromkeys(tuple(q) for q in offers))
    for q in offer:
        study._roles(q)
        if not q or not set(q)<=set(focus):
            raise Held('unqualified contrast offer')
    offer = tuple(sorted(offer,key=lambda q:(prod(len(domains[a]) for a in q),len(q))))
    meanings = tuple((a,study.meanings[a]) for a in focus)
    proof,*parts = separate_each(domains,basis,bounds,focus,p.decision_vector,offer,
                                 package_budget=package_budget,cell_budget=cell_budget)
    if len(parts)!=len(p.labels):
        raise Held('incomplete contrast decision vector')
    witness = p.concrete(proof.example)
    fixed = witness if proof.selected==() else None
    def inquiry(pr):
        if pr.selected is None:
            return 'NO_SUFFICIENT_OFFER',()
        if pr.selected==():
            return 'IDENTIFIED',()
        if package_budget is None:
            return 'SINGLE_PROJECTION',(tuple(pr.selected),)
        return 'PACKAGE',tuple(map(tuple,pr.selected))
    components = []
    for j,(label,part) in enumerate(zip(p.labels,parts)):
        example = p.concrete(part.example)[j]
        identified = example if part.selected==() else None
        kind,measurements = inquiry(part)
        components.append(dict(label=label,identified=identified,witness=example,
                               proof=part,request_kind=kind,measurements=measurements))
    vector = tuple(r['identified'] for r in components)
    if ((fixed is not None and fixed!=vector)
            or (fixed is None and all(x is not None for x in vector))):
        raise Held('joint and component identification disagree')
    request_kind,measurements = inquiry(proof)
    observed = None
    panel = next((x for x in study.panels.values() if set(focus)<=set(x.axes)),None)
    if panel is not None:
        if study._read(panel.axes)['answer'].ref!=panel.receipt.ref:
            raise Held('changed observation')
        idx = tuple(panel.axes.index(a) for a in focus)
        table = {}
        for row,n in cells(panel.receipt):
            c = tuple(row[j] for j in idx)
            table[c] = table.get(c,0)+n
        observed = (panel.receipt.ref,p.concrete(table))
        if fixed != observed[1]:
            raise Held('family and retained observed profile disagree')
    if (study.evidence()!=(basis,domains,bounds)
            or any(study.meanings[a]!=m for a,m in meanings)):
        raise Held('contrast evidence changed')
    return dict(profile=p,lens=lens,basis=basis,margin=margin.receipt.ref,
                meanings=meanings,focus=focus,outside=outside,proof=proof,
                identified=fixed,observed=observed,witness=witness,
                requested=proof.selected if proof.selected else None,
                components=tuple(components),request_kind=request_kind,
                requested_measurements=measurements,
                grade='DESCRIPTIVE_COMMON_SUPPORT_ONLY')


def test_simpson_reversal_and_explicit_weights():
    p=Profile((('G',1),),1,((0,9,1),(1,1,9)),(),
              (Standard('balanced',((0,F(1,2)),(1,F(1,2)))),))
    table={(1,0,0):1,(0,1,0):1,(0,0,0):8,
           (1,1,1):8,(1,0,1):1,(0,1,1):1}
    assert p.concrete(table)==(1,-1,-1,-1)
    import pytest
    with pytest.raises(ValueError,match='changed measured'):
        p.concrete({**table,(1,0,0):2})


def test_partial_common_support_is_not_pooled_scope():
    p=Profile((('G',1),),1,((0,2,2),(1,0,2)),(),
              (Standard('common',((0,F(1)),)),))
    table={(1,0,0):1,(1,1,0):1,(0,0,0):1,(0,1,0):1,(1,1,1):2}
    assert p.common==(0,)
    assert p.concrete(table)==(1,0,0)


def test_actual_family_direction_requires_joint():
    from itertools import combinations, product
    from mastra.families import Basis,Bound,match,separate
    b=Basis('fixture','wave','raw','common',('members',4))
    d=dict.fromkeys(('G','Y','L'),(0,1))
    pairs=tuple(combinations(d,2))
    bs=[Bound(b,'pair',match(**dict(zip(k,v))),F(1,4),F(1,4))
        for k in pairs for v in product((0,1),repeat=2)]
    p=Profile((('G',1),),1,((0,1,1),(1,1,1)),(),
              (Standard('balanced',((0,F(1,2)),(1,F(1,2)))),))
    q=separate(d,b,bs,tuple(d),p.code,(*pairs,tuple(d)))
    assert q.selected==tuple(d)
    assert {p.concrete(t) for t in q.conflict}=={(0,1,-1,0),(0,-1,1,0)}
    import z3 as z
    def residual(t):
        return z.Or(*(v!=0 for v in p.terms(t)[1:3]))
    assert separate(d,b,bs,tuple(d),residual,pairs).selected==()
