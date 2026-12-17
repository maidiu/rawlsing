"""Selective collective withdrawal while retaining a distinct material course.

The C198 schedule census owns exact local target evaluation. This is a
monotone withdrawal calculation, not a bargaining model, simultaneous
execution of different schedules, or a claim of empirical collective power.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require
from C198_COLLECTIVE_REPRODUCTION_POWER import Inquiry, Budget, _minimal, _cuts, read as collective_read


@dataclass(frozen=True)
class Contest:
    opposed: str
    protected: str
    warrant: str
    withdrawers: tuple | None = None  # None: all local controllers; (): none


@dataclass(frozen=True)
class InquiryPair:
    material: Inquiry
    contests: tuple
    warrant: str
    work_budget: int = 200000


def _text(x):return type(x) is str and 0<len(x.strip())<=4096


def _eligible(rows,grade):
    if grade=='all_modeled':return rows
    if grade=='current_access_resolved':return tuple(r for r in rows if r['current_resolved'])
    require(grade=='path_access_uncontingent','unknown collective access grade')
    return tuple(r for r in rows if r['path_uncontingent'])


def _envelope(opposed,protected,allowed,budget,*,conservative):
    # To certify a cut, defeat every possible opposed schedule and retain a
    # witnessed protected one. Reverse envelopes bound unknown classifications.
    opp=tuple(r for r in opposed if r['state']!='NO_MATCH') if conservative else tuple(r for r in opposed if r['state']=='MATCH')
    keep=tuple(r for r in protected if r['state']=='MATCH') if conservative else tuple(r for r in protected if r['state']!='NO_MATCH')
    base=dict(opposed_ids=tuple(r['episode'] for r in opp),protected_ids=tuple(r['episode'] for r in keep))
    if not keep:return dict(base,cuts=(),complete=True,blocking_candidates=0,examined_candidates=0)
    # A cut may only draw from independently specified coalition membership.
    edges=tuple(frozenset(r['controllers'])&allowed for r in opp)
    minimal,mc=_minimal(edges,budget)
    if not mc:return dict(base,cuts=(),complete=False,blocking_candidates=None,examined_candidates=0)
    candidates,cc=_cuts(minimal,budget)
    cuts=[];examined=0
    for cut in candidates:
        survivors=[]
        for r in keep:
            if not budget.charge():return dict(base,cuts=tuple(cuts),complete=False,blocking_candidates=len(candidates) if cc else None,examined_candidates=examined)
            if not cut.intersection(r['controllers']):survivors.append(r['episode'])
        examined+=1
        if survivors:cuts.append((tuple(sorted(cut)),tuple(survivors)))
    # A larger withdrawal cannot restore a protected schedule that a smaller
    # blocking cut has eliminated. Filtering minimal opposed cuts is complete.
    return dict(base,cuts=tuple(cuts),complete=cc,blocking_candidates=len(candidates) if cc else None,examined_candidates=examined)


def _contest(opposed,protected,allowed,budget):
    lower=_envelope(opposed,protected,allowed,budget,conservative=True)
    upper=_envelope(opposed,protected,allowed,budget,conservative=False)
    initially=('WITNESSED_OPPOSED_COURSE' if any(r['state']=='MATCH' for r in opposed) else
               'UNMAPPED_OPPOSED_COURSE' if any(r['state']=='UNMAPPED' for r in opposed) else 'NO_OPPOSED_COURSE')
    if lower['cuts']:
        if lower['cuts'][0][0]==():state='ALREADY_EXCLUDED_WITH_PROTECTED_WITNESS'
        elif initially=='WITNESSED_OPPOSED_COURSE':state='SELECTIVE_WITHDRAWAL_WITNESSED_IN_MODEL'
        else:state='CONSERVATIVE_WITHDRAWAL_WITHOUT_INITIAL_OPPOSED_WITNESS'
    elif upper['complete'] and not upper['cuts']:state='NO_SELECTIVE_WITHDRAWAL_IN_OUTER_ENVELOPE'
    elif not lower['complete'] or not upper['complete']:state='UNSEARCHED_SELECTIVE_WITHDRAWAL_BUDGET'
    else:state='UNRESOLVED_SELECTIVE_WITHDRAWAL'
    return dict(state=state,initial_opposed=initially,conservative=lower,outer=upper,
                classification_complete=all(r['state']!='UNMAPPED' for r in (*opposed,*protected)),
                grade='CONSERVATIVE_CUT_WITH_WITNESS_VS_OUTER_POSSIBILITY_NOT_ACTUAL_COLLECTIVE_ACTION')


def read(q,*,admitted):
    require(type(admitted) is tuple and type(q) is InquiryPair and q in admitted and _text(q.warrant)
            and type(q.material) is Inquiry and q.material in admitted and type(q.contests) is tuple
            and 1<=len(q.contests)<=64 and type(q.work_budget) is int and 1<=q.work_budget<=2000000,
            'unadmitted selective collective inquiry')
    names={t.name for t in q.material.targets}
    for c in q.contests:
        require(type(c) is Contest and c in admitted and _text(c.warrant) and c.opposed in names
                and c.protected in names and c.opposed!=c.protected and (c.withdrawers is None or
                type(c.withdrawers) is tuple and len(c.withdrawers)<=256 and all(_text(v) for v in c.withdrawers)
                and len(set(c.withdrawers))==len(c.withdrawers)),'unadmitted or invalid collective contest')
    require(len(set(q.contests))==len(q.contests),'duplicate collective contest')
    material=collective_read(q.material,admitted=admitted)
    if material['state'] not in ('COMPLETE_BOUNDED_COLLECTIVE_POWER','PARTIAL_COLLECTIVE_POWER'):
        return dict(state=material['state'],material=material,groups=(),selected=None,actual_history=None,probability=None)
    budget=Budget(q.work_budget);groups=[]
    for g in material['groups']:
        local=set(g['controllers']);by={x['target'].name:x for x in g['targets']};contests=[]
        require(set(by)==names,'changed material target census')
        for c in q.contests:
            allowed=frozenset(local if c.withdrawers is None else local.intersection(c.withdrawers))
            absent=() if c.withdrawers is None else tuple(sorted(set(c.withdrawers)-local))
            opp=by[c.opposed]['rows'];keep=by[c.protected]['rows']
            require(tuple(r['episode'] for r in opp)==tuple(r['episode'] for r in keep)==g['episode_ids'],
                    'changed common local schedule census')
            tiers=[]
            for grade in ('all_modeled','current_access_resolved','path_access_uncontingent'):
                a,b=_eligible(opp,grade),_eligible(keep,grade)
                require(tuple(r['episode'] for r in a)==tuple(r['episode'] for r in b),'changed access eligibility')
                tiers.append((grade,_contest(a,b,allowed,budget)))
            contests.append(dict(contest=c,allowed=tuple(sorted(allowed)),absent_withdrawers=absent,tiers=tuple(tiers)))
        groups.append(dict(scope=g['scope'],episode_ids=g['episode_ids'],contests=tuple(contests)))
    complete=all(t['conservative']['complete'] and t['outer']['complete'] and t['classification_complete']
                 for g in groups for c in g['contests'] for _,t in c['tiers'])
    return dict(state='COMPLETE_BOUNDED_SELECTIVE_POWER' if complete else 'PARTIAL_SELECTIVE_POWER',
                material=material,groups=tuple(groups),work_used=budget.used,selected=None,probability=None,actual_history=None,
                grade='SELECTIVE_MONOTONE_MODELED_WITHDRAWAL_NOT_BARGAINING_OR_JOINT_ENACTMENT')
