"""CEI-B55: empirical fractures of a supplied concept coarsening.

Retain raw joint response profiles; originate conservative refinements, not
semantic or causal authority. All comparisons use one measured count frame.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import prod


@dataclass(frozen=True)
class Fracture:
    group: tuple
    left: object
    right: object
    context: tuple
    n_left: int
    n_right: int
    joint_tv: F
    marginal_tv: tuple


@dataclass(frozen=True)
class Revision:
    concept: str
    targets: tuple
    contexts: tuple
    cases: int
    original: tuple
    proposed: tuple
    fractures: tuple
    unresolved_pairs: tuple
    profiles: tuple
    excess_brier: F
    complete_states: tuple
    grade: str = 'OBSERVED_DESCRIPTIVE_REFINEMENT_NOT_SEMANTIC_AUTHORITY'


def _tv(a,b):
    return sum(abs(x-y) for x,y in zip(a,b))/2


def _distribution(count):
    n=sum(count)
    return tuple(F(v,n) for v in count) if n else None


def _marginal(p, domain, index, states):
    out=dict.fromkeys(states,F())
    for v,q in zip(domain,p): out[v[index]]+=q
    return tuple(out.values())


def fracture(rows,axes,concept,targets,contexts,domains,groups,*,max_cells=65536,max_comparisons=65536):
    """Find observed counterexamples to a declared coarse concept.

    Complete-state profiles define the unique coarsest exact refinement on
    the supplied contexts and target law. Incomplete states stay singleton:
    non-overlap is not evidence of equivalence, and no global minimality is
    claimed for incomplete support. All raw target tuples remain intact.
    """
    axes=tuple(axes); targets=tuple(targets); contexts=tuple(contexts)
    roles=(concept,*targets,*contexts); groups=tuple(tuple(g) for g in groups)
    if (not targets or len(set(roles))!=len(roles) or len(set(axes))!=len(axes)
        or not set(roles)<=set(axes) or set(domains)!=set(roles)
        or type(max_cells) is not int or max_cells<1
        or type(max_comparisons) is not int or max_comparisons<0):
        raise ValueError('invalid concept roles or domain bound')
    d={a:tuple(domains[a]) for a in roles}
    if any(not v or len(set(v))!=len(v) for v in d.values()):
        raise ValueError('invalid response domain')
    flat=tuple(v for g in groups for v in g)
    if any(not g for g in groups) or len(set(flat))!=len(flat) or set(flat)!=set(d[concept]):
        raise ValueError('coarsening must partition exact concept states')
    if prod(len(d[a]) for a in roles)>max_cells:
        raise ValueError('concept cell bound exceeded')
    if sum(len(g)*(len(g)-1)//2 for g in groups)*prod(len(d[a]) for a in contexts)>max_comparisons:
        raise ValueError('concept comparison bound exceeded')
    ctx=tuple(product(*(d[a] for a in contexts))); out=tuple(product(*(d[a] for a in targets)))
    ix={v:i for i,v in enumerate(out)}
    cube={(s,c):[0]*len(out) for s in d[concept] for c in ctx}
    idx={a:axes.index(a) for a in roles}
    domain_sets={a:set(v) for a,v in d.items()}
    total=0
    for row,n in rows:
        if len(row)!=len(axes) or type(n) is not int or n<0:
            raise ValueError('invalid count cell')
        if any(row[idx[a]] not in domain_sets[a] for a in roles):
            raise ValueError('unclassified raw response')
        s=row[idx[concept]]; c=tuple(row[idx[a]] for a in contexts)
        y=tuple(row[idx[a]] for a in targets)
        cube[s,c][ix[y]]+=n; total+=n
    if not total: raise ValueError('empty observed frame')
    ps={k:_distribution(v) for k,v in cube.items()}
    complete=tuple(s for s in d[concept] if all(ps[s,c] is not None for c in ctx))
    complete_set=set(complete)
    splits=[]; fractures=[]; unresolved=[]; regret=F()
    for group in groups:
        classes={}
        for s in group:
            key=('PROFILE',tuple(ps[s,c] for c in ctx)) if s in complete_set else ('HELD',s)
            classes.setdefault(key,[]).append(s)
        splits.extend(tuple(v) for v in classes.values())
        for a,b in combinations(group,2):
            missing=[]
            for c in ctx:
                p,q=ps[a,c],ps[b,c]
                if p is None or q is None:
                    missing.append(c); continue
                if p!=q:
                    fractures.append(Fracture(group,a,b,c,sum(cube[a,c]),sum(cube[b,c]),_tv(p,q),
                        tuple((t,_tv(_marginal(p,out,i,d[t]),_marginal(q,out,i,d[t])))
                              for i,t in enumerate(targets))))
            if missing: unresolved.append((group,a,b,tuple(missing)))
        # In-sample excess multiclass Brier due to the original coarsening:
        # weighted squared distance to pooled law, not predictive gain.
        for c in ctx:
            pool=_distribution(tuple(sum(cube[s,c][i] for s in group) for i in range(len(out))))
            if pool is None: continue
            for s in group:
                if ps[s,c] is not None:
                    regret+=sum(cube[s,c])*sum((x-y)**2 for x,y in zip(ps[s,c],pool))
    profiles=tuple((s,c,tuple(zip(out,cube[s,c]))) for s in d[concept] for c in ctx)
    return Revision(concept,targets,contexts,total,groups,tuple(splits),tuple(fractures),
                    tuple(unresolved),profiles,regret/total,complete)


def fracture_study(study,panel,concept,targets,contexts,domains,groups,**options):
    """Existing Study owner; supplied raw domains and grouping remain proposals."""
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel); study._roles(panel)
    p=study.panels[panel]; before=study._read(panel)['answer']
    meanings=tuple(study.meanings[a] for a in panel)
    if before.ref!=p.receipt.ref: raise Held('changed retained panel')
    rows=cells(before)
    # A declared domain may include unsupported states, but must cover every
    # retained cell, including zeros. The owner grants no new meaning here.
    result=fracture(rows,panel,concept,targets,contexts,domains,groups,**options)
    if (study._read(panel)['answer'].ref!=before.ref or
        tuple(study.meanings[a] for a in panel)!=meanings):
        raise Held('changed retained conceptual grounds')
    return dict(receipt=before.ref,product_root=p.product_root,components=p.components,
                meanings=meanings,revision=result)
