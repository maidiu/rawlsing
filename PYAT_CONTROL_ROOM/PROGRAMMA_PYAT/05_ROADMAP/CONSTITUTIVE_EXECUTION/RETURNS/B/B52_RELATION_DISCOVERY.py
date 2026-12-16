"""CEI-B52: exact descriptive rival discovery on one retained joint.

Numerical kernel is source-neutral; only discover_study enters MASTRA's
admitted owner. No new issuer, causal estimate, survey inference or draw.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import comb


@dataclass(frozen=True)
class Rival:
    direction: str
    kind: str
    null: str
    alternative: str
    witness: tuple


@dataclass(frozen=True)
class Relation:
    pair: tuple
    context: tuple
    tables: tuple
    pooled: tuple
    local: tuple
    edges: tuple
    interaction: tuple
    minorities: tuple
    rivals: tuple


@dataclass(frozen=True)
class Atlas:
    axes: tuple
    cases: int
    positive_patterns: int
    relations: tuple
    visited_by_order: tuple
    remaining_by_order: tuple
    row_passes: int


def _directions(t):
    a,b,c,d = t
    def delta(x,y,z,w):
        return F(w,z+w)-F(y,x+y) if x+y and z+w else None
    return delta(a,b,c,d),delta(a,c,b,d)


def _sum(tables):
    return tuple(map(sum,zip(*tables)))


def _sign(x):
    return None if x is None else (x>0)-(x<0)


def _relation(rows,pair,context,axes,minority_max):
    i,j = pair
    grid = {v:[0]*4 for v in product((0,1),repeat=len(context))}
    for r,n in rows:
        grid[tuple(r[k] for k in context)][2*r[i]+r[j]] += n
    tables = {v:tuple(t) for v,t in grid.items()}
    pooled = _directions(_sum(tables.values()))
    local = {v:_directions(t) for v,t in tables.items()}
    names = ('forward','reverse')
    edges, minority, rivals = [],[],[]
    for k in range(len(context)):
        for parent in product((0,1),repeat=len(context)-1):
            lo,hi = (parent[:k]+(b,)+parent[k:] for b in (0,1))
            base = _directions(_sum((tables[lo],tables[hi])))
            for child in (lo,hi):
                edges.append((axes[context[k]],parent,child,base,local[child]))
    interaction = []
    for h,direction in enumerate(names):
        values = tuple((v,d[h]) for v,d in local.items())
        known = tuple((v,d) for v,d in values if d is not None)
        signs = {_sign(d) for _,d in known}
        # Full factorial difference, not estimable with any unsupported arm.
        coefficient = (sum(((-1)**(len(context)-sum(v))*d for v,d in known),F())
                       if len(known)==len(values) else None)
        interaction.append(coefficient)
        if len(signs-{0})>1:
            rivals.append(Rival(direction,'SIGN_FRACTURE','common directional sign',
                'opposing associations in distinct observed contexts',known))
        if pooled[h] is not None and pooled[h]!=0 and known and len(known)==len(values):
            if signs=={0}:
                rivals.append(Rival(direction,'COMPOSITION_COMPATIBLE',
                    'nonzero within-context association',
                    'pooled association compatible with composition alone',known))
            elif signs=={-_sign(pooled[h])}:
                rivals.append(Rival(direction,'POOLED_REVERSAL','pooled sign travels to each context',
                    'every supported context reverses pooled sign',known))
        if len(context) and len({d for _,d in known})>1:
            rivals.append(Rival(direction,'HETEROGENEITY','one risk difference across contexts',
                'context-dependent risk difference',known))
        if len(context)>1 and coefficient:
            rivals.append(Rival(direction,'HIGHER_ORDER','risk difference is additive over proper context subsets',
                'nonzero full factorial context interaction',((context,coefficient),)))
        for v,t in tables.items():
            a,b,c,d = t
            arms = ((a,b),(c,d)) if h==0 else ((a,c),(b,d))
            for arm,counts in enumerate(arms):
                den=sum(counts)
                for outcome,n in enumerate(counts):
                    if n and F(n,den)<=minority_max:
                        minority.append((direction,v,arm,outcome,n,den))
    return Relation(tuple(axes[k] for k in pair),tuple(axes[k] for k in context),
        tuple(tables.items()),pooled,tuple(local.items()),tuple(edges),tuple(interaction),
        tuple(minority),tuple(rivals))


def scan(rows,axes,partitions,*,budget,max_order,minority_max=F(1,4),cell_budget=65536):
    """Bounded, outcome-independent interleaving of context orders.

    Rows are count cells, not reconstructed people. Only explicitly classified
    event states may be collapsed. Unknown arms remain None, never zero risk.
    All pair directions use the same measured cells; no marginal multiplication.
    """
    axes=tuple(axes)
    if (len(axes)<2 or len(set(axes))!=len(axes) or set(partitions)!=set(axes)
        or type(budget) is not int or budget<0 or type(max_order) is not int
        or not 0<=max_order<=len(axes)-2 or type(minority_max) is not F
        or not 0<minority_max<F(1,2) or type(cell_budget) is not int
        or cell_budget<4 or 4*(2**max_order)>cell_budget):
        raise ValueError('invalid roles or bounded search')
    maps=[]
    for a in axes:
        pos,neg=map(frozenset,partitions[a])
        if not pos or not neg or pos&neg:
            raise ValueError('ambiguous event partition')
        maps.append({**dict.fromkeys(neg,0),**dict.fromkeys(pos,1)})
    compressed=defaultdict(int)
    for r,n in rows:
        if len(r)!=len(axes) or type(n) is not int or n<0:
            raise ValueError('invalid count cell')
        try: key=tuple(m[v] for m,v in zip(maps,r))
        except KeyError as e: raise ValueError('unclassified response state') from e
        if n: compressed[key]+=n
    if not compressed: raise ValueError('empty observed frame')
    positive=tuple(compressed.items())
    pairs=tuple(combinations(range(len(axes)),2))
    def requests(order):
        for pair in pairs:
            for context in combinations((i for i in range(len(axes)) if i not in pair),order):
                yield pair,context
    total={k:len(pairs)*comb(len(axes)-2,k) for k in range(len(axes)-1)}
    visited=dict.fromkeys(total,0)
    streams={k:iter(requests(k)) for k in range(max_order+1)}
    result=[]
    while streams and len(result)<budget:
        for k in tuple(streams):
            request=next(streams[k],None)
            if request is None:
                del streams[k]; continue
            result.append(_relation(positive,*request,axes,minority_max))
            visited[k]+=1
            if len(result)==budget: break
    return Atlas(axes,sum(compressed.values()),len(positive),tuple(result),
        tuple(visited.items()),tuple((k,n-visited[k]) for k,n in total.items()),
        len(positive)*len(result))


def discover_study(study,panel,**options):
    """Actual existing Study consumer; no acquisition or change of authority."""
    from mastra.inquiry import Study
    from mastra.predict import cells
    from mastra.families import Held
    if type(study) is not Study: raise Held('admitted Study required')
    panel=tuple(panel)
    study._roles(panel)
    p=study.panels[panel]
    before=study._read(panel)['answer']
    meanings=tuple(study.meanings[a] for a in panel)
    if before.ref!=p.receipt.ref: raise Held('changed retained panel')
    rows=cells(before)
    for i,a in enumerate(panel):
        study._partition(a,{r[i] for r,n in rows})
    atlas=scan(rows,panel,{a:(m.positive,m.negative) for a,m in zip(panel,meanings)},**options)
    if (study._read(panel)['answer'].ref!=before.ref or
        tuple(study.meanings[a] for a in panel)!=meanings):
        raise Held('changed retained discovery grounds')
    return dict(receipt=before.ref,product_root=p.product_root,components=p.components,
        meanings=meanings,atlas=atlas,grade='OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY')
