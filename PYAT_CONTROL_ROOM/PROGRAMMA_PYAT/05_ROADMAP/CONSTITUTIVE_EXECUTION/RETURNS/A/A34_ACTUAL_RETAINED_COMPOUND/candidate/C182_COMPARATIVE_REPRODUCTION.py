"""Compare historically particular reproductive possibilities without pooling.

C181 owns the complete schedule census. This adapter compares only explicit
semantic correspondences, retains unaligned dimensions and exact witnesses.
No inferred common class ontology, frequency, law or selected history.
"""
from dataclasses import dataclass
from fractions import Fraction
from C115_BECOMING_FORMATIONS import require
from C181_DISTRIBUTIVE_REPRODUCTION_FRONTIER import Inquiry,read


@dataclass(frozen=True)
class Side:
    inquiry: Inquiry
    scope: tuple
    assumptions: tuple
    episode_ids: tuple
    withdrawn: tuple
    access: str  # possible, current or path
    warrant: str


@dataclass(frozen=True)
class Axis:
    name: str
    kind: str  # exact need attainment, bearer burden or reserve in this adapter
    left: tuple
    right: tuple
    unit: str
    left_scale: tuple=(1,1)
    right_scale: tuple=(1,1)
    warrant: str=''


@dataclass(frozen=True)
class Comparison:
    left: Side
    right: Side
    axes: tuple
    warrant: str
    pair_budget: int=100000


def _text(x):return type(x) is str and 0<len(x.strip())<=3000

def _scale(x):return type(x) is tuple and len(x)==2 and all(type(i) is int and 1<=i<=10**9 for i in x)


def _group(report,side):
    require(type(side.episode_ids) is tuple and bool(side.episode_ids)
            and all(_text(e) for e in side.episode_ids)
            and side.episode_ids==tuple(sorted(set(side.episode_ids))), 'exact sorted episode census required')
    matches=tuple(g for g in report['groups'] if g['scope']==side.scope and g['assumptions']==side.assumptions
                  and tuple(sorted(r['episode_id'] for r in g['rows']))==side.episode_ids)
    require(len(matches)==1,'unbound exact distributive group')
    g=matches[0];cuts=tuple(c for c in g['cuts'] if c['withdrawn']==side.withdrawn)
    require(len(cuts)==1 and side.access in ('possible','current','path'),'unbound distribution access contrast')
    key={'possible':'eligible','current':'current_access_resolved','path':'access_uncontingent_path'}[side.access]
    eligible=set(cuts[0][key]);rows=tuple(r for r in g['rows'] if r['episode_id'] in eligible)
    require(len(rows)==len(eligible),'changed eligible witness census')
    return g,rows,cuts[0]


def _menu(g):
    stock=tuple(sorted(dict(g['rows'][0]['stock'])))
    require(all(tuple(sorted(dict(r['stock'])))==stock for r in g['rows']),'changed resource census')
    return {'need':tuple((k,b) for k,b,_ in g['claims']),
            'burden':tuple((b,) for b in g['bearers']),'reserve':tuple((k,) for k in stock)}


def _validate_axes(axes,left,right,admitted):
    require(type(axes) is tuple and 1<=len(axes)<=64,'bounded explicit reproduction correspondence required')
    names=set();used_l=set();used_r=set()
    for a in axes:
        require(type(a) is Axis and a in admitted and _text(a.name) and a.name not in names and _text(a.warrant)
                and a.kind in ('need','burden','reserve') and type(a.left) is tuple and type(a.right) is tuple
                and a.left in left[a.kind] and a.right in right[a.kind]
                and (a.kind,a.left) not in used_l and (a.kind,a.right) not in used_r
                and _text(a.unit) and _scale(a.left_scale) and _scale(a.right_scale)
                and (a.kind!='need' or a.left_scale==a.right_scale==(1,1)), 'unadmitted or unbound reproductive axis')
        names.add(a.name);used_l.add((a.kind,a.left));used_r.add((a.kind,a.right))
    return tuple((k,v) for k,vs in left.items() for v in vs if (k,v) not in used_l),tuple((k,v) for k,vs in right.items() for v in vs if (k,v) not in used_r)


def _profile(rows,axes,side):
    out={}
    for r in rows:
        e=r['outcome'];burden=dict(e.burdens);stock=dict(r['stock']);values=[]
        for a in axes:
            loc=getattr(a,side);scale=getattr(a,side+'_scale')
            if a.kind=='need':value=Fraction(int(loc[0] in e.attained))
            else:value=Fraction((burden.get(loc[0],0) if a.kind=='burden' else stock[loc[0]])*scale[0],scale[1])
            values.append((value.numerator,value.denominator))
        out.setdefault(tuple(values),[]).append(r['episode_id'])
    return {k:tuple(v) for k,v in sorted(out.items())}


def _weak(a,b,kinds):
    return all((x[0]*y[1]<=y[0]*x[1] if k=='burden' else x[0]*y[1]>=y[0]*x[1]) for x,y,k in zip(a,b,kinds))


def contrast_profiles(left,right,kinds,budget):
    """Exact set difference and optional cross-side weak-coverage witnesses."""
    shared=tuple(k for k in left if k in right)
    only_l=tuple(k for k in left if k not in right);only_r=tuple(k for k in right if k not in left)
    required=len(left)*len(right)
    if required>budget:
        return dict(shared=shared,only_left=only_l,only_right=only_r,coverage=None,
                    state='UNSEARCHED_CROSS_DOMINANCE_BUDGET',pair_checks=0,pair_checks_required=required)
    # Retain at least one exact covering profile per counterpart, not a selected schedule.
    l_covers={};r_covers={}
    for a in left:
        for b in right:
            if _weak(a,b,kinds):l_covers.setdefault(b,a)
            if _weak(b,a,kinds):r_covers.setdefault(a,b)
    return dict(shared=shared,only_left=only_l,only_right=only_r,
                coverage=dict(left_covers_right=tuple((k,l_covers.get(k)) for k in right),
                              right_covers_left=tuple((k,r_covers.get(k)) for k in left)),
                state='COMPLETE_BOUNDED_PROJECTED_CONTRAST',pair_checks=required,pair_checks_required=required)


def compare(comparison,*,admitted):
    require(type(admitted) is tuple and type(comparison) is Comparison and comparison in admitted
            and _text(comparison.warrant) and type(comparison.pair_budget) is int and 1<=comparison.pair_budget<=2000000,
            'unadmitted comparative reproduction inquiry')
    l,r=comparison.left,comparison.right
    require(all(type(s) is Side and s in admitted and type(s.inquiry) is Inquiry and s.inquiry in admitted
                and _text(s.warrant) for s in (l,r)) and l.access==r.access,
            'unadmitted or unlike access-grade comparison')
    lr=read(l.inquiry,admitted=admitted);rr=lr if l.inquiry==r.inquiry else read(r.inquiry,admitted=admitted)
    if not lr['groups'] or not rr['groups']:
        return dict(state='UNSEARCHED_DISTRIBUTION_CENSUS',left=lr,right=rr,selected=None,actual_history=None)
    lg,ls,lc=_group(lr,l);rg,rs,rc=_group(rr,r)
    lu,ru=_validate_axes(comparison.axes,_menu(lg),_menu(rg),admitted)
    lp=_profile(ls,comparison.axes,'left');rp=_profile(rs,comparison.axes,'right')
    result=contrast_profiles(lp,rp,tuple(a.kind for a in comparison.axes),comparison.pair_budget)
    return dict(result,comparison=comparison,left_profiles=tuple(lp.items()),right_profiles=tuple(rp.items()),
                left_unaligned=lu,right_unaligned=ru,left_group=lg,right_group=rg,left_cut=lc,right_cut=rc,
                left_no_eligible_witness=not bool(ls),right_no_eligible_witness=not bool(rs),
                grade='EXPLICIT_PROJECTED_MODEL_COMPARISON_NOT_GENERAL_LAW_OR_WELFARE',
                selected=None,probability=None,actual_history=None)
