"""Recruit actual local collective-power courts into incumbent formation origination.

No new model invocation, collective motive, world authority or compulsory edit.
The independently admitted material inquiry is replayed against this history.
"""
from dataclasses import dataclass,asdict
from C115_BECOMING_FORMATIONS import require,episode_id
from C124_FORWARD_RECIPIENT import replay
from C198_COLLECTIVE_REPRODUCTION_POWER import Inquiry,read as collective_read
from C199_SELECTIVE_COLLECTIVE_POWER import InquiryPair,read as selective_read
from C202_HISTORICAL_POWER_TRANSFORMATION import TransitionInquiry,read as transition_read


@dataclass(frozen=True)
class PowerContext:
    parent_id: str
    field_scope: tuple
    inquiry: Inquiry | InquiryPair | TransitionInquiry
    warrant: str
    examples: int = 4
    target_budget: int = 8
    contest_budget: int = 8


def _bounded(rows,n):
    return dict(examples=tuple(rows[:n]),count=len(rows),omitted=max(0,len(rows)-n))


def _target(row,eid,n):
    parents=tuple(r for r in row['rows'] if r['episode']==eid)
    require(len(parents)==1,'unbound collective target parent')
    p=parents[0];tiers=[]
    for grade,t in row['tiers']:
        tiers.append((grade,dict(witnessed_consent=_bounded(t['witnessed_minimal_consent'],n),
            outer_consent=_bounded(t['outer_minimal_consent'],n),outer_blockers=_bounded(t['outer_minimal_blockers'],n),
            witnessed_complete=t['witnessed_complete'],outer_complete=t['outer_complete'],blocker_complete=t['blocker_complete'],
            target_classification_complete=t['target_classification_complete'],grade=t['grade'])))
    return dict(target=asdict(row['target']),parent=dict(state=p['state'],conditions=p['conditions'],controllers=p['controllers'],
            current_resolved=p['current_resolved'],path_uncontingent=p['path_uncontingent']),
            match_count=sum(r['state']=='MATCH' for r in row['rows']),unmapped_count=sum(r['state']=='UNMAPPED' for r in row['rows']),
            no_match_count=sum(r['state']=='NO_MATCH' for r in row['rows']),tiers=tuple(tiers))


def _envelope(value,eid,n):
    rows=tuple(dict(withdrawal=c,protected_witnesses=_bounded(ids,n),parent_survives=eid in ids) for c,ids in value['cuts'][:n])
    return dict(cuts=dict(examples=rows,count=len(value['cuts']),omitted=max(0,len(value['cuts'])-n)),
                opposed_count=len(value['opposed_ids']),protected_count=len(value['protected_ids']),
                parent_opposed=eid in value['opposed_ids'],parent_protected=eid in value['protected_ids'],
                complete=value['complete'],blocking_candidates=value['blocking_candidates'],examined_candidates=value['examined_candidates'])


def _contest(row,eid,n):
    tiers=tuple((grade,dict(state=t['state'],initial_opposed=t['initial_opposed'],classification_complete=t['classification_complete'],
                            conservative=_envelope(t['conservative'],eid,n),outer=_envelope(t['outer'],eid,n),grade=t['grade']))
                for grade,t in row['tiers'])
    return dict(contest=asdict(row['contest']),allowed=row['allowed'],absent_withdrawers=row['absent_withdrawers'],tiers=tiers)


def _difference(value,eid,n):
    def rows(items):
        return dict(count=len(items),omitted=max(0,len(items)-n),examples=tuple(
            dict(withdrawal=r['withdrawal'],mapped=r['mapped'],missing=r['missing'],
                 witnesses=_bounded(r['witnesses'],n),parent_is_witness=eid in r['witnesses']) for r in items[:n]))
    return dict({k:rows(value[k]) for k in ('distinctive','covered','unknown','unsearched')},complete=value['complete'])


def _transformation(report,eid,scope,n,contest_budget):
    q=report['inquiry'];base=dict(state=report['state'],predecessor=q.parent_id,warrant=q.warrant,
        before_state=report['before']['state'],after_state=report['after']['state'],
        controller_correspondences=_bounded(tuple(asdict(x) for x in q.controllers),n),
        grade=report['grade'],selected=None)
    if report['state']=='HELD_LOCAL_COLLECTIVE_COURT':
        return dict(base,contests=(),omitted_contests=(),comparison_work=None)
    groups=tuple(g for g in report['groups'] if eid in g['episode_ids'])
    require(len(groups)==1 and groups[0]['scope']==scope,'unbound successor power transformation group')
    g=groups[0];contests=[]
    for x in g['contests'][:contest_budget]:
        tiers=[]
        for grade,t in x['tiers']:
            tiers.append((grade,dict(relation=t['relation'],exact=t['exact'],before_state=t['before']['state'],
                after_state=t['after']['state'],before_initial_opposed=t['before']['initial_opposed'],
                after_initial_opposed=t['after']['initial_opposed'],gains=_difference(t['gains'],eid,n),
                losses=_difference(t['losses'],eid,n),grade=t['grade'])))
        contests.append(dict(axis=asdict(x['axis']),tiers=tuple(tiers)))
    return dict(base,predecessor_group=_bounded(report['predecessor_group'],n),successor_group=_bounded(g['episode_ids'],n),
                unaligned_before=g['unaligned_before'],unaligned_after=g['unaligned_after'],contests=tuple(contests),
                omitted_contests=tuple(asdict(x['axis']) for x in g['contests'][contest_budget:]),comparison_work=report['comparison_work'])


def context(parent,field,fabric,history,structural,*,admitted):
    require(type(admitted) is tuple and type(structural) is PowerContext and structural in admitted
            and structural.parent_id==episode_id(parent) and structural.field_scope==parent.scope==field.scope
            and type(structural.inquiry) in (Inquiry,InquiryPair,TransitionInquiry) and structural.inquiry in admitted
            and history is not None and history in admitted and type(structural.warrant) is str
            and 0<len(structural.warrant.strip())<=3000 and type(structural.examples) is int and 1<=structural.examples<=16
            and all(type(x) is int and 1<=x<=16 for x in (structural.target_budget,structural.contest_budget)),
            'unadmitted or stale collective formation context')
    original=structural.inquiry;q=original.after if type(original) is TransitionInquiry else original
    material=q.material if type(q) is InquiryPair else q
    require(material.history==history and material in admitted,'collective context does not concern this conditional history')
    family,pairs=replay(history,admitted=admitted)
    require(family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' and sum(e==parent and f.scope==field.scope for e,f in pairs)==1,
            'unbound collective context parent')
    transformation=transition_read(original,admitted=admitted) if type(original) is TransitionInquiry else None
    selective=(transformation['after'] if transformation is not None else selective_read(q,admitted=admitted)) if type(q) is InquiryPair else None
    report=collective_read(q,admitted=admitted) if selective is None else selective['material']
    eid=structural.parent_id;groups=tuple(g for g in report['groups'] if eid in g['episode_ids'])
    require(len(groups)==1 and groups[0]['scope']==field.scope,'unbound local collective material group')
    group=groups[0];n=structural.examples
    if selective is None:contests=()
    else:
        matched=tuple(g for g in selective['groups'] if eid in g['episode_ids'])
        require(len(matched)==1 and matched[0]['episode_ids']==group['episode_ids'] and matched[0]['scope']==field.scope,
                'changed selective material group')
        contests=matched[0]['contests']
    return dict(grade='COLLECTIVE_MODELED_REPRODUCTIVE_POWER_NOT_ACTUAL_AGENCY',parent=eid,scope=field.scope,
                warrant=structural.warrant,collective_state=report['state'],selective_state=None if selective is None else selective['state'],
                local_controllers=group['controllers'],local_episode_count=len(group['episode_ids']),
                targets=tuple(_target(t,eid,n) for t in group['targets'][:structural.target_budget]),
                omitted_targets=tuple(t['target'].name for t in group['targets'][structural.target_budget:]),
                contests=tuple(_contest(t,eid,n) for t in contests[:structural.contest_budget]),
                omitted_contests=tuple(asdict(t['contest']) for t in contests[structural.contest_budget:]),
                collective_work=report['work_used'],selective_work=None if selective is None else selective['work_used'],
                power_transformation=None if transformation is None else _transformation(transformation,eid,field.scope,n,structural.contest_budget),
                caution='Consent and withdrawal sets describe exact model conditions, not actor agreement, collective consciousness, strategic action or required edits. Retained courses are not simultaneous enacted schedules. Unknown and bounded results cannot establish absent power.',selected=None)
