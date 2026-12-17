"""Recruit verified heterogeneous science into material formation origination.

B156 owns the retained conjecture and assessment; B155 owns source reads.
No lens is converted to an actual material observation or a world rule.
"""
from dataclasses import dataclass,asdict
import json
from C115_BECOMING_FORMATIONS import require,episode_id
from UNIVERSAL_EVIDENCE_INTERFACE import digest


@dataclass(frozen=True)
class ScienceContext:
    parent_id: str
    field_scope: tuple
    history: tuple
    warrant: str
    examples: int=8


def context(parent,field,fabric,science,*,admitted,prior_frames=()):
    from B156_OBSERVATION_CONTINUATION import Record,replay_chain
    from B155_OBSERVATION_SCIENCE import read,relation_menu
    require(type(admitted) is tuple and type(science) is ScienceContext and science in admitted
            and science.parent_id==episode_id(parent) and science.field_scope==parent.scope==field.scope
            and type(science.history) is tuple and 1<=len(science.history)<=128
            and all(type(r) is Record for r in science.history)
            and type(prior_frames) is tuple and len(prior_frames)==len(science.history)-1
            and type(science.warrant) is str and science.warrant.strip() and len(science.warrant)<=3000
            and type(science.examples) is int and 1<=science.examples<=32,
            'unadmitted heterogeneous scientific/material context')
    # Historical frames are not current admissions. Always reconstruct the
    # latest scientific read using the actual current fabric and caller tuple.
    r=replay_chain(science.history,(*prior_frames,(fabric,admitted)))
    require(r==science.history[-1] and r.snapshot==fabric.snapshot_digest,
            'changed current heterogeneous scientific record')
    source=read(r.inquiry,fabric,admitted=admitted,row_cap=r.config.row_cap)
    require(source['snapshot']==r.snapshot and digest(source)==r.read_pin,
            'changed heterogeneous scientific read')
    operands=[]
    for a in r.inquiry.operands:
        rows=source['operands'][a.name]
        operands.append(dict(name=a.name,meaning=a.meaning,functional=a.functional,warrant=a.warrant,
                            lenses=tuple(asdict(l) for l in a.lenses),examples=rows[:science.examples],
                            omitted=max(0,len(rows)-science.examples),count=len(rows)))
    relations=[]
    for rel in relation_menu(r.inquiry):
        pairs=source['relations'][rel.name]
        relations.append(dict(definition=asdict(rel),pairs=tuple(dict(left=x[:science.examples],right=y[:science.examples],
            left_omitted=max(0,len(x)-science.examples),right_omitted=max(0,len(y)-science.examples))
            for x,y in pairs)))
    assessment=None
    if r.assessment is not None:
        a=json.loads(r.assessment)
        require(a['snapshot']==r.snapshot and a['grade']=='SCOPED_EVIDENTIAL_SUPPORT_NOT_CAUSAL_IDENTIFICATION',
                'changed heterogeneous scientific assessment scope')
        assessment=dict(grade=a['grade'],rivals=a['rivals'],concepts=a['concepts'],
                        atoms=tuple((n,v,s,len(p),len(q),len(other)) for n,v,s,p,q,other in a['atoms']),
                        relation_assessment=tuple(row[:5] for row in a.get('relation_assessment',())),
                        assessment_digest=digest(a))
    return dict(record=r.identity,history=tuple(x.identity for x in science.history),snapshot=r.snapshot,
                source_read_pin=r.read_pin,question=r.inquiry.question,warrant=science.warrant,
                operands=tuple(operands),relations=tuple(relations),
                proposal=None if r.proposal is None else json.loads(r.proposal),assessment=assessment,
                grade='HETEROGENEOUS_EVIDENCE_CONTEXT_NOT_MATERIAL_FACT_OR_CAUSAL_WARRANT')
