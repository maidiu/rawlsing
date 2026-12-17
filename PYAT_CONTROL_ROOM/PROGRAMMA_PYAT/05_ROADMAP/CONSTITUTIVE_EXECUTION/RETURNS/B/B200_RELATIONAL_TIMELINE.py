"""Dated relational scientific cuts for the shared historical engines.

Each independently qualified B198 graph is read in its own cut and context.
Explicit bindings preserve every local proposition while giving the model
unique historical probe names. No relation fact is transported across cuts.
"""
from dataclasses import asdict,dataclass
from UNIVERSAL_EVIDENCE_INTERFACE import digest
from B155_OBSERVATION_SCIENCE import ScienceHold,_text
from B169_TEMPORAL_MECHANISMS import Cut
from B198_RELATIONAL_SCIENCE import GraphInquiry,assess


@dataclass(frozen=True)
class Slice:
    cut:str
    inquiry:GraphInquiry
    warrant:str


@dataclass(frozen=True)
class Binding:
    name:str
    cut:str
    local:str
    warrant:str


@dataclass(frozen=True)
class Timeline:
    cuts:tuple[Cut,...]
    slices:tuple[Slice,...]
    bindings:tuple[Binding,...]
    warrant:str


def validate(q,admitted):
    if (type(q) is not Timeline or type(admitted) is not tuple or q not in admitted or not _text(q.warrant)
            or type(q.cuts) is not tuple or not 2<=len(q.cuts)<=16 or type(q.slices) is not tuple
            or len(q.slices)!=len(q.cuts) or type(q.bindings) is not tuple or not 1<=len(q.bindings)<=16):
        raise ScienceHold('unadmitted relational timeline')
    cuts={};slices={};local={}
    for c,s in zip(q.cuts,q.slices):
        if (type(c) is not Cut or c not in admitted or not all(_text(v) for v in (c.key,c.at,c.warrant))
                or c.key in cuts or c.at in cuts.values()):raise ScienceHold('unadmitted or duplicate relational historical cut')
        if (type(s) is not Slice or s not in admitted or s.cut!=c.key or not _text(s.warrant)
                or type(s.inquiry) is not GraphInquiry or s.inquiry not in admitted or s.inquiry.at!=c.at):
            raise ScienceHold('unadmitted or cross-date relational slice')
        cuts[c.key]=c.at;slices[c.key]=s.inquiry
        for p in s.inquiry.probes:local[c.key,p.name]=p
    names=set();seen=set();by={}
    for b in q.bindings:
        if (type(b) is not Binding or b not in admitted or not all(_text(v) for v in (b.name,b.cut,b.local,b.warrant))
                or b.name in names or (b.cut,b.local) not in local or (b.cut,b.local) in seen):
            raise ScienceHold('unadmitted or ambiguous historical relation probe')
        names.add(b.name);seen.add((b.cut,b.local));by[b.name]=tuple(cuts).index(b.cut)
    if seen!=set(local):raise ScienceHold('incomplete historical relation probe census')
    return slices,local,by


def assemble(q,observations,admitted):
    slices,local,by=validate(q,admitted)
    if tuple(observations)!=tuple(slices):raise ScienceHold('changed relational historical slice census')
    snapshots={o['snapshot'] for o in observations.values()}
    if len(snapshots)!=1:raise ScienceHold('mixed relational historical evidence snapshots')
    readings={k:dict(o['concepts']) for k,o in observations.items()}
    if any(set(readings[k])!={p.name for p in s.probes} for k,s in slices.items()):
        raise ScienceHold('changed historical relational probe census')
    labels=tuple(sorted((b.name,readings[b.cut][b.local]) for b in q.bindings))
    result=dict(grade='QUALIFIED_DATED_RELATIONAL_CONSEQUENCES_NOT_ACTUAL_HISTORY_OR_CAUSAL_IDENTIFICATION',
        snapshot=next(iter(snapshots)),concepts=labels,scope_pin=digest(asdict(q)),
        slices=tuple((k,asdict(slices[k]),o) for k,o in observations.items()),
        probe_bindings=tuple(asdict(b) for b in q.bindings))
    return result,by


def scope(q,fabric,admitted):
    slices,_,_=validate(q,admitted)
    observations={k:assess(s,fabric,admitted=admitted) for k,s in slices.items()}
    result,by=assemble(q,observations,admitted)
    if result['snapshot']!=fabric.snapshot_digest:raise ScienceHold('changed relational historical evidence snapshot')
    return result,by
