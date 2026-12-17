"""Recruit explicit cross-formation trajectory contrast into C170 origination.

A comparator is a modeled scientific challenge, never an imported material
rule, automatic history selection or authorized social transformation.
"""
from dataclasses import dataclass,asdict
from C115_BECOMING_FORMATIONS import require,episode_id
from C124_FORWARD_RECIPIENT import replay
from C195_COMPARATIVE_MATERIAL_TRAJECTORIES import Comparison,compare
from C193_TEMPORAL_FORMATION_CONTEXT import _rival,_source
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric


@dataclass(frozen=True)
class ComparativeContext:
    parent_id: str
    field_scope: tuple
    comparison: Comparison
    local: str  # left or right; explicit position in admitted comparative inquiry
    warrant: str
    counterpart_fabric: EvidenceFabric | None = None
    examples: int = 4


def _bounded(rows,n):
    return dict(examples=tuple(rows[:n]),count=len(rows),omitted=max(0,len(rows)-n))


def _side_scope(report,side,projection,n):
    if report is None or projection is None:
        return dict(state='HELD_LOCAL_COURT',scope=None,profiles=None)
    return dict(state=report['state'],scope=projection['scope'],
                episode_count=len(projection['episode_ids']),exact=_bounded(tuple(projection['exact'].items()),n),
                partial=_bounded(tuple(projection['partial'].items()),n))


def _summary(report,eid,n):
    out=[]
    for r in report['rivals']:
        rows=tuple(x for x in r['paths'] if x['episode']==eid)
        require(len(rows)==1,'unbound local rival path')
        row=rows[0];indices=row['matching_vectors']
        examples=() if indices is None else tuple((r['vectors'][i][0],len(r['vectors'][i][1])) for i in indices[:n])
        out.append(dict(mechanism=_rival(r['rival']),state=row['state'],mapped=row['mapped'],
                        complete=r['explanation'].complete,matching_count=None if indices is None else len(indices),
                        matching_examples=examples,matching_omitted=None if indices is None else max(0,len(indices)-n),
                        witness_grade='LOGICAL_MODEL_WITNESSES_NOT_PROBABILITY'))
    return tuple(out)


def context(parent,field,fabric,history,structural,*,admitted):
    require(type(admitted) is tuple and type(structural) is ComparativeContext and structural in admitted
            and structural.parent_id==episode_id(parent) and structural.field_scope==parent.scope==field.scope
            and type(structural.comparison) is Comparison and structural.comparison in admitted
            and structural.local in ('left','right') and history is not None and history in admitted
            and type(structural.warrant) is str and 0<len(structural.warrant.strip())<=3000
            and type(structural.examples) is int and 1<=structural.examples<=16,
            'unadmitted or stale comparative material context')
    q=structural.comparison;local=structural.local;other='right' if local=='left' else 'left'
    side=getattr(q,local);counter=getattr(q,other);n=structural.examples
    require(side.inquiry.history==history,'comparative context does not concern this conditional history')
    # Establish local parent even if a source conflict prevents comparison.
    family,pairs=replay(history,admitted=admitted)
    require(family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' and sum(e==parent and f.scope==field.scope for e,f in pairs)==1
            and (side.episode_ids is None or structural.parent_id in side.episode_ids),
            'unbound comparative parent or scope')
    counterpart=structural.counterpart_fabric
    require((counter.evidence is None and counterpart is None) or
            (counter.evidence is not None and type(counterpart) is EvidenceFabric and counterpart in admitted
             and counter.evidence.request.snapshot_digest==counterpart.snapshot_digest),
            'unbound counterpart evidence fabric')
    if side.evidence is not None:
        require(type(fabric) is EvidenceFabric and fabric in admitted and side.evidence.request.snapshot_digest==fabric.snapshot_digest,
                'unbound local evidence fabric')
    local_fabric=fabric if side.evidence is not None else None
    kwargs={local+'_fabric':local_fabric,other+'_fabric':counterpart}
    report=compare(q,admitted=admitted,**kwargs)
    lr=report[local];rr=report[other];lp=report[local+'_projection'];rp=report[other+'_projection']
    source=tuple((k,None if report[k+'_evidence'] is None else _source(report[k+'_evidence'])) for k in (local,other))
    base=dict(grade='COMPARATIVE_FORMATION_CHALLENGE_NOT_TRANSPORT_OR_ACTUAL_HISTORY',state=report['state'],
              parent=structural.parent_id,warrant=structural.warrant,local=side.name,counterpart=counter.name,
              axes=tuple(asdict(a) for a in q.axes),local_unaligned=report[local+'_unaligned'],
              counterpart_unaligned=report[other+'_unaligned'],source=source,
              local_scope=_side_scope(lr,side,lp,n),counterpart_scope=_side_scope(rr,counter,rp,n),
              local_rival_courts_complete=report.get('local_rival_courts_complete'),selected=None)
    if lp is None or rp is None:
        return dict(base,comparison_state='HELD_LOCAL_TRAJECTORY_COURT',local_profile=None,contrast=None,local_rivals=(),linked_rivals=())
    match=tuple(row for row in lp['audit'] if row[0]==structural.parent_id)
    require(len(match)==1,'unbound comparative parent profile')
    _,raw,projected=match[0]
    paths=tuple(route for eid,route in lr['paths'] if eid==structural.parent_id)
    require(len(paths)==1 and paths[0][-1]==parent,'changed comparative parent route')
    rows=tuple(row for row in report[local+'_contrast'] if structural.parent_id in row['episodes'])
    contrast=None;linked=[]
    if None in projected:
        require(not rows,'partial profile treated as exact')
        state='LOCAL_UNMAPPED_PROFILE'
    else:
        require(len(rows)==1,'unbound exact comparative profile')
        row=rows[0];state=row['state'];contrast=dict(vector=row['vector'],state=state,
                 local_witnesses=_bounded(row['episodes'],n),counterparts=_bounded(row['counterparts'],n),
                 possible_partial=None if row['possible_partial'] is None else _bounded(row['possible_partial'],n))
        for link in report['rival_contrasts']:
            for shared in link['shared_profiles']:
                if shared['vector']!=projected:continue
                item=dict(link=asdict(link['link']))
                for k in (local,other):
                    x=shared[k];rows=x['paths']
                    if k==local:rows=tuple(v for v in rows if v[0]==structural.parent_id)
                    # Do not send all matched-vector indices; retain counts and exact states.
                    rows=tuple((eid,st,None if ids is None else len(ids)) for eid,st,ids in rows)
                    item[k]=dict(mechanism=_rival(x['local_rival']),complete=x['complete'],paths=_bounded(rows,n))
                linked.append(item)
    return dict(base,comparison_state=state,local_profile=dict(raw=raw,projected=projected),contrast=contrast,
                local_rivals=_summary(lr,structural.parent_id,n),linked_rivals=tuple(linked),
                local_lineage=tuple((name,audit) for eid,name,audit in lr.get('lineage_audit',()) if eid==structural.parent_id),
                historical_uncertainty=bool(parent.prior_unresolved or parent.unresolved or parent.access_contingent))
