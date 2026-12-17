"""Recruit whole temporal/material challenges into incumbent material origination.

This is a proposal context, not a theory-to-transformation compiler. C188/191
own structural and source qualification; C170/C173 own edits and continuation.
"""
from dataclasses import dataclass, asdict
from C115_BECOMING_FORMATIONS import require, episode_id
from C188_MATERIAL_TRAJECTORY_COMPARISON import Inquiry,Rival,TemporalRival,read as material_compare
from C191_EVIDENCE_MATERIAL_TRAJECTORY_COMPARISON import Prepared,read as evidence_compare


@dataclass(frozen=True)
class TemporalContext:
    parent_id: str
    field_scope: tuple
    inquiry: Inquiry
    warrant: str
    evidence: Prepared | None = None
    examples: int = 4


def _rival(rival):
    base = dict(warrant=rival.warrant,baseline=rival.baseline,interventions=rival.interventions,
                correspondences=tuple(asdict(m) for m in rival.mappings))
    if type(rival) is Rival:
        return dict(base,kind='PERSISTENT_BACKGROUND',name=rival.account.name,account=rival.account.data(),persistent=rival.persistent)
    require(type(rival) is TemporalRival,'unknown temporal structural rival')
    return dict(base,kind='ENDOGENOUS_TEMPORAL_COMPOSITION',name=rival.name,
                stages=tuple((s.label,s.account.data()) for s in rival.stages),
                transitions=tuple(dict(target=asdict(t.target),parents=tuple(asdict(p) for p in t.parents),
                                       table=t.table,identity=t.id) for t in rival.transitions))


def _source(prepared):
    # Never send raw retained source records to a material proposal callback.
    # Exact source records and correspondence remain in the admitted preparation.
    return dict(state=prepared.state,snapshot=prepared.projection.snapshot_digest,
                resolutions=tuple(dict(slot=r.binding.variable,state=r.state,record_ids=tuple(b for b,_ in r.retained_records),
                                       excluded_record_ids=tuple(b for b,_ in r.excluded_mode_records))
                                  for r in prepared.projection.resolutions),
                rival_mappings=tuple(tuple(dict(slot=c.slot,time=c.time,variable=c.variable,state=state,mapped=value)
                                           for c,_,state,value in rows) for _,rows in prepared.audits))


def context(parent,field,fabric,history,structural,*,admitted):
    require(type(admitted) is tuple and type(structural) is TemporalContext and structural in admitted
            and structural.parent_id==episode_id(parent) and structural.field_scope==parent.scope==field.scope
            and type(structural.inquiry) is Inquiry and structural.inquiry in admitted
            and history is not None and history in admitted and structural.inquiry.history==history
            and type(structural.warrant) is str and 0<len(structural.warrant.strip())<=3000
            and type(structural.examples) is int and 1<=structural.examples<=16,
            'unadmitted or stale temporal material context')
    source = None
    if structural.evidence is None:
        report = material_compare(structural.inquiry,admitted=admitted)
    else:
        p = structural.evidence
        require(type(p) is Prepared and p in admitted and p.request.inquiry==structural.inquiry
                and p.request.snapshot_digest==fabric.snapshot_digest,'unbound retained temporal evidence')
        result = evidence_compare(fabric,p,admitted=admitted)
        source = _source(result['prepared']);report = result['comparison']
    if report is None:
        from C124_FORWARD_RECIPIENT import replay
        family,pairs = replay(history,admitted=admitted)
        require(family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' and sum(e==parent and f.scope==field.scope for e,f in pairs)==1,
                'unbound held temporal parent')
        return dict(grade='TEMPORAL_MATERIAL_CONTEXT_NOT_CAUSAL_IDENTIFICATION',state='HELD_EVIDENCE_NO_TEMPORAL_COMPARISON',
                    parent=structural.parent_id,warrant=structural.warrant,source=source,rivals=(),selected=None)
    matches = tuple(route for eid,route in report['paths'] if eid==structural.parent_id)
    require(len(matches)==1 and matches[0][-1]==parent,'unbound temporal material parent')
    profiles = dict(report['profiles'])
    require(structural.parent_id in profiles,'unbound temporal profile')
    rivals = []; n = structural.examples
    for r in report['rivals']:
        rows = tuple(x for x in r['paths'] if x['episode']==structural.parent_id)
        require(len(rows)==1,'unbound temporal rival path')
        row = rows[0]; matches = row['matching_vectors']
        # Unsearched is None; never present it as zero matches.
        examples = () if matches is None else tuple((r['vectors'][i][0],len(r['vectors'][i][1])) for i in matches[:n])
        rivals.append(dict(mechanism=_rival(r['rival']),state=row['state'],mapped=row['mapped'],
                           complete=r['explanation'].complete,worlds_checked=r['explanation'].worlds_checked,
                           predicted_vector_count=len(r['vectors']),matching_vector_count=None if matches is None else len(matches),
                           matching_examples=examples,matching_omitted=None if matches is None else max(0,len(matches)-n),
                           witness_count_grade='LOGICAL_MODEL_WITNESSES_NOT_PROBABILITY'))
    return dict(grade='TEMPORAL_MATERIAL_CONTEXT_NOT_CAUSAL_IDENTIFICATION',state=report['state'],parent=structural.parent_id,
                warrant=structural.warrant,times=structural.inquiry.times,
                cells=tuple(asdict(c) for c in structural.inquiry.cells),modeled_profile=profiles[structural.parent_id],
                lineage=tuple((name,audit) for eid,name,audit in report.get('lineage_audit',()) if eid==structural.parent_id),
                source=source,rivals=tuple(rivals),sibling_episodes=tuple(eid for eid,_ in report['paths'] if eid!=structural.parent_id),
                historical_uncertainty=bool(parent.prior_unresolved or parent.unresolved or parent.access_contingent),selected=None)
