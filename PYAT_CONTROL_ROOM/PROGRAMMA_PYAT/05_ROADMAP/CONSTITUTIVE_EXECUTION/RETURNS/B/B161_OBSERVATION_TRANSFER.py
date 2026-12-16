"""Independently qualified conceptual transfer between heterogeneous inquiries.

The old proposal is a conjecture, not evidence for the new setting. Exact
semantic, literal and relation correspondences are separately admitted. The
translated theory is assessed on the receiving evidence without pooling.
"""
from dataclasses import asdict,dataclass,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold,validate,relation_menu,assess,_text
from B156_OBSERVATION_CONTINUATION import replay_chain


@dataclass(frozen=True)
class OperandCorrespondence:
    old: str
    new: str
    warrant: str


@dataclass(frozen=True)
class LiteralCorrespondence:
    operand: str
    old: str  # canonical JSON
    new: str
    warrant: str


@dataclass(frozen=True)
class RelationCorrespondence:
    old: str
    new: str
    reversed: bool
    warrant: str


@dataclass(frozen=True)
class Transfer:
    predecessor: str
    receiving_inquiry: object
    operands: tuple[OperandCorrespondence,...]
    literals: tuple[LiteralCorrespondence,...]
    relations: tuple[RelationCorrespondence,...]
    warrant: str


@dataclass(frozen=True)
class Comparison:
    transfer: Transfer
    predecessor: str
    old_snapshot: str
    new_snapshot: str
    proposal: str
    assessment: str
    rival_changes: tuple
    concept_changes: tuple
    grade: str
    identity: str


def _canon(s):
    if type(s) is not str or len(s.encode())>4096:raise ScienceHold('invalid mapped literal')
    try:v=json.loads(s)
    except (ValueError,RecursionError) as exc:raise ScienceHold('invalid mapped literal') from exc
    if canonical(v)!=s:raise ScienceHold('noncanonical mapped literal')
    return v


def _translate(r,q,t,admitted):
    if type(t) is not Transfer or t not in admitted or t.predecessor!=r.identity or t.receiving_inquiry!=q or not _text(t.warrant):
        raise ScienceHold('unadmitted or unrelated conceptual transfer')
    target=validate(q,admitted)
    old={a.name:a for a in r.inquiry.operands};old_rel={a.name:a for a in relation_menu(r.inquiry)};new_rel={a.name:a for a in relation_menu(q)}
    if any(type(x) is not tuple or len(x)>1024 for x in (t.operands,t.literals,t.relations)):raise ScienceHold('bounded transfer correspondence census required')
    om={};lm={};rm={};used_o=set();used_l=set();used_r=set()
    for m in t.operands:
        if type(m) is not OperandCorrespondence or m not in admitted or not _text(m.warrant) or m.old not in old or m.new not in target or m.old in om or m.new in om.values() or old[m.old].functional!=target[m.new].functional:
            raise ScienceHold('unadmitted, noninjective or incompatible operand correspondence')
        om[m.old]=m.new
    for m in t.literals:
        if type(m) is not LiteralCorrespondence or m not in admitted or not _text(m.warrant) or m.operand not in om or (m.operand,m.old) in lm:
            raise ScienceHold('unadmitted or duplicate literal correspondence')
        _canon(m.old);lm[m.operand,m.old]=_canon(m.new)
        if sum(1 for k,v in lm.items() if k[0]==m.operand and canonical(v)==m.new)>1:raise ScienceHold('noninjective literal correspondence')
    for m in t.relations:
        if type(m) is not RelationCorrespondence or m not in admitted or not _text(m.warrant) or type(m.reversed) is not bool or m.old not in old_rel or m.new not in new_rel or m.old in rm or m.new in {a.new for a in rm.values()}:
            raise ScienceHold('unadmitted or duplicate relation correspondence')
        a,b=old_rel[m.old],new_rel[m.new];expected=(om.get(a.left),om.get(a.right));actual=(b.right,b.left) if m.reversed else (b.left,b.right)
        if a.kind!=b.kind or expected!=actual:raise ScienceHold('incompatible transferred relation endpoints or kind')
        rm[m.old]=m
    if r.proposal is None:raise ScienceHold('no prior theory to transfer')
    packet=json.loads(r.proposal)
    def expr(e):
        op,*v=e
        if op=='eq':
            key=(v[0],canonical(v[1]))
            if v[0] not in om or key not in lm:raise ScienceHold('missing operand or literal correspondence')
            used_o.add(v[0]);used_l.add(key);return [op,om[v[0]],lm[key]]
        if op=='rel':
            if v[0] not in rm:raise ScienceHold('missing relation correspondence')
            m=rm[v[0]];a=old_rel[v[0]];used_o.update((a.left,a.right));used_r.add(v[0]);operator=v[1]
            if m.reversed:operator={'eq':'eq','ne':'ne','lt':'gt','gt':'lt','le':'ge','ge':'le'}[operator]
            return [op,m.new,operator]
        if op=='concept':return e
        if op in ('and','or','not'):return [op,*(expr(x) for x in v)]
        raise ScienceHold('unbound transferred proposition')
    out=dict(reason=packet['reason'],concepts=[dict(c,expr=expr(c['expr'])) for c in packet['concepts']],rivals=[dict(v,claims=[expr(e) for e in v['claims']]) for v in packet['rivals']])
    if used_o!=set(om) or used_l!=set(lm) or used_r!=set(rm):raise ScienceHold('unused transfer correspondences')
    return out


def compare(history,frames,q,fabric,transfer,*,admitted,row_cap=100000,node_cap=256,pair_cap=100000):
    r=replay_chain(history,frames);packet=_translate(r,q,transfer,admitted)
    new=assess(q,fabric,packet,admitted=admitted,row_cap=row_cap,node_cap=node_cap,pair_cap=pair_cap)
    old=json.loads(r.assessment)
    def differences(key):
        before={x[0]:x[1] for x in old[key]};after={x[0]:x[1] for x in new[key]}
        if set(before)!=set(after):raise ScienceHold('lost transferred conceptual identity')
        return tuple((k,before[k],after[k]) for k in sorted(before))
    c=Comparison(transfer,r.identity,r.snapshot,new['snapshot'],canonical(packet),canonical(new),differences('rivals'),differences('concepts'),
                 'QUALIFIED_CONJECTURE_TRANSFER_NOT_GENERAL_LAW_CAUSAL_OR_EMPIRICAL_AUTHORITY','')
    return replace(c,identity=digest({k:v for k,v in asdict(c).items() if k!='identity'}))


def verify(comparison,history,frames,fabric,*,admitted,**limits):
    if type(comparison) is not Comparison or comparison!=compare(history,frames,comparison.transfer.receiving_inquiry,fabric,comparison.transfer,admitted=admitted,**limits):
        raise ScienceHold('changed comparative assessment')
    return comparison
