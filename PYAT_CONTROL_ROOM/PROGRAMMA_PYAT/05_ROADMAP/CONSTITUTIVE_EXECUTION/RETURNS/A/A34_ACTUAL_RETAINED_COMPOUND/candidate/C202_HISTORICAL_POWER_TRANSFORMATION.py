"""Compare selective collective capabilities across one exact formation transition.

A coalition capability means some subgroup can selectively withdraw, not that
all its members withdrawing would preserve another course. Independent local
meaning/identity correspondences are required. No pooled formations or events.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require
from C198_COLLECTIVE_REPRODUCTION_POWER import Budget
from C199_SELECTIVE_COLLECTIVE_POWER import InquiryPair,Contest,read as selective_read


@dataclass(frozen=True)
class ControllerAxis:
    name: str
    before: str | None
    after: str | None
    warrant: str


@dataclass(frozen=True)
class ContestAxis:
    before: Contest
    after: Contest
    warrant: str


@dataclass(frozen=True)
class TransitionInquiry:
    before: InquiryPair
    after: InquiryPair
    parent_id: str
    controllers: tuple
    contests: tuple
    warrant: str
    comparison_budget: int = 200000


def _text(x):return type(x) is str and 0<len(x.strip())<=4096


def _validate(q,admitted):
    require(type(admitted) is tuple and type(q) is TransitionInquiry and q in admitted
            and type(q.before) is InquiryPair and type(q.after) is InquiryPair and q.before in admitted and q.after in admitted
            and _text(q.parent_id) and _text(q.warrant) and type(q.controllers) is tuple and len(q.controllers)<=512
            and type(q.contests) is tuple and 1<=len(q.contests)<=64 and type(q.comparison_budget) is int
            and 1<=q.comparison_budget<=2000000,'unadmitted historical collective comparison')
    b,a=q.before.material.history,q.after.material.history
    require(a.root==b.root and len(a.stages)==len(b.stages)+1 and a.stages[:-1]==b.stages
            and a.stages[-1].parent_id==q.parent_id,'unbound material history transition')
    for c in q.controllers:
        require(type(c) is ControllerAxis and c in admitted and _text(c.name) and _text(c.warrant)
                and (c.before is not None or c.after is not None) and all(v is None or _text(v) for v in (c.before,c.after)),
                'unadmitted controller correspondence')
    require(len({c.name for c in q.controllers})==len(q.controllers) and all(
        len({getattr(c,k) for c in q.controllers if getattr(c,k) is not None})==sum(getattr(c,k) is not None for c in q.controllers)
        for k in ('before','after')),'ambiguous comparative controller identity')
    for c in q.contests:
        require(type(c) is ContestAxis and c in admitted and _text(c.warrant) and c.before in q.before.contests
                and c.after in q.after.contests,'unadmitted comparative contest meaning')
    require(len(set(q.contests))==len(q.contests),'duplicate comparative contest')


def _project(envelope,mapping):
    rows=[];unmapped=[]
    for cut,ids in envelope['cuts']:
        missing=tuple(v for v in cut if v not in mapping)
        row=dict(withdrawal=cut,witnesses=ids,mapped=None if missing else tuple(sorted(mapping[v] for v in cut)),missing=missing)
        (unmapped if missing else rows).append(row)
    return dict(rows=tuple(rows),unaligned=tuple(unmapped),complete=envelope['complete'])


def _difference(source,other,budget):
    # A witnessed capability on one side is certainly distinctive only when
    # every possible sufficient subgroup on the other side is accounted for.
    out=[];covered=[];unknown=list(source['unaligned']);unsearched=[]
    if not other['complete'] or other['unaligned']:
        unknown.extend(source['rows'])
    else:
        other_sets=tuple(frozenset(r['mapped']) for r in other['rows'])
        for row in source['rows']:
            candidate=frozenset(row['mapped'])
            if not budget.charge():unsearched.append(row);continue
            for s in other_sets:
                if not budget.charge():unsearched.append(row);break
                if s<=candidate:covered.append(row);break
            else:out.append(row)
    return dict(distinctive=tuple(out),covered=tuple(covered),unknown=tuple(unknown),unsearched=tuple(unsearched),
                complete=source['complete'] and other['complete'] and not unknown and not unsearched)


def _exact(low,upper):
    return (low['complete'] and upper['complete'] and not low['unaligned'] and not upper['unaligned'] and
            {r['mapped'] for r in low['rows']}=={r['mapped'] for r in upper['rows']})


def _compare(before,after,left,right,budget):
    bl,bu=(_project(before[k],left) for k in ('conservative','outer'))
    al,au=(_project(after[k],right) for k in ('conservative','outer'))
    gains=_difference(al,bu,budget);losses=_difference(bl,au,budget)
    exact=_exact(bl,bu) and _exact(al,au) and gains['complete'] and losses['complete']
    relation=('REORGANIZED' if gains['distinctive'] and losses['distinctive'] else
              'EXPANDED' if gains['distinctive'] else 'CONTRACTED' if losses['distinctive'] else 'SAME_CAPABILITY') if exact else 'PARTIALLY_IDENTIFIED_CAPABILITY_CHANGE'
    return dict(relation=relation,exact=exact,gains=gains,losses=losses,
                before=dict(state=before['state'],initial_opposed=before['initial_opposed'],conservative=bl,outer=bu),
                after=dict(state=after['state'],initial_opposed=after['initial_opposed'],conservative=al,outer=au),
                grade='CAPABILITY_OF_SOME_WITHDRAWING_SUBGROUP_NOT_ALL_MEMBERS_WITHDRAWING')


def read(q,*,admitted):
    _validate(q,admitted)
    before=selective_read(q.before,admitted=admitted);after=selective_read(q.after,admitted=admitted)
    valid=('COMPLETE_BOUNDED_SELECTIVE_POWER','PARTIAL_SELECTIVE_POWER')
    base=dict(inquiry=q,before=before,after=after,selected=None,actual_history=None,probability=None,
              grade='MODELED_CONDITIONAL_COLLECTIVE_CAPABILITY_TRANSFORMATION_NOT_ACTUAL_HISTORY')
    if before['state'] not in valid or after['state'] not in valid:
        return dict(base,state='HELD_LOCAL_COLLECTIVE_COURT',groups=())
    old=tuple(g for g in before['groups'] if q.parent_id in g['episode_ids'])
    require(len(old)==1,'unbound exact collective predecessor group');old=old[0]
    oldmat=tuple(g for g in before['material']['groups'] if q.parent_id in g['episode_ids'])
    require(len(oldmat)==1 and oldmat[0]['episode_ids']==old['episode_ids'],'changed predecessor group census')
    lset=set(oldmat[0]['controllers']);rset={v for g in after['material']['groups'] for v in g['controllers']}
    left={c.before:c.name for c in q.controllers if c.before is not None};right={c.after:c.name for c in q.controllers if c.after is not None}
    require(set(left)<=lset and set(right)<=rset,'foreign controller correspondence')
    budget=Budget(q.comparison_budget);groups=[]
    for g,material in zip(after['groups'],after['material']['groups']):
        require(g['episode_ids']==material['episode_ids'] and g['scope']==material['scope'],'changed successor group census')
        rows=[]
        for axis in q.contests:
            b=tuple(x for x in old['contests'] if x['contest']==axis.before);a=tuple(x for x in g['contests'] if x['contest']==axis.after)
            require(len(b)==len(a)==1,'unbound comparative contest result')
            bt,at=dict(b[0]['tiers']),dict(a[0]['tiers']);require(tuple(bt)==tuple(at),'changed access-tier comparison')
            tiers=tuple((grade,_compare(bt[grade],at[grade],left,right,budget)) for grade in bt)
            rows.append(dict(axis=axis,tiers=tiers))
        groups.append(dict(scope=g['scope'],episode_ids=g['episode_ids'],unaligned_before=tuple(sorted(lset-set(left))),
                     unaligned_after=tuple(sorted(set(material['controllers'])-set(right))),contests=tuple(rows)))
    require(len(groups)==len(after['groups'])==len(after['material']['groups']),'lost successor material group')
    complete=all(t['exact'] for g in groups for c in g['contests'] for _,t in c['tiers'])
    return dict(base,state='COMPLETE_BOUNDED_POWER_TRANSFORMATION' if complete else 'PARTIAL_POWER_TRANSFORMATION',
                predecessor_group=old['episode_ids'],groups=tuple(groups),comparison_work=budget.used)
