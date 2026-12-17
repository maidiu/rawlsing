"""Reopen retained material formations under explicitly changed evidence.

Historical admission is not current admission. Re-run the same material
owner, preserve the physical alternative identities and compare challenges;
never substitute newly generated history for new evidence.
"""
from dataclasses import dataclass
import UNIVERSAL_EVIDENCE_INTERFACE as u
from C115_BECOMING_FORMATIONS import require
from C169_MATERIAL_FORMATION_SCREEN import Inquiry, screen_material


@dataclass(frozen=True)
class Rechallenge:
    before: Inquiry
    after: Inquiry


def _inventory(fabric):
    require(type(fabric) is u.EvidenceFabric and type(fabric.history) is tuple
            and type(fabric.active) is tuple and type(fabric.revoked) is frozenset,
            'invalid retained material evidence inventory')
    require(all(type(b) is u.Bundle and u.digest(b.data())==b.id for b in fabric.history),
            'changed retained bundle bytes')
    ids=tuple(b.id for b in fabric.history)
    active,revoked=set(fabric.active),set(fabric.revoked)
    require(len(set(ids))==len(ids) and len(active)==len(fabric.active)
            and not active&revoked and active|revoked<=set(ids),
            'invalid active/revoked bundle partition')
    return ids,active,revoked


def evidence_change(before,after):
    ids,a,r=_inventory(before); new_ids,b,s=_inventory(after)
    require(before.snapshot_digest!=after.snapshot_digest and
            after.history[:len(ids)]==before.history and new_ids[:len(ids)]==ids
            and r<=s and not (set(ids)-a)&b,
            'not a retained evidence extension or withdrawal')
    return dict(added=new_ids[len(ids):],activated=tuple(sorted(b-a)),
                withdrawn=tuple(sorted(a-b)),newly_revoked=tuple(sorted(s-r)),
                before=before.snapshot_digest,after=after.snapshot_digest)


def _material_identity(report):
    m=report['material']
    return (m.state,m.visited,m.held,tuple((row['name'],row['material_id'],row['recipe'],
            tuple(w[0] for w in row['witnesses'])) for row in report['formations']))


def reopen(parent,field,before_fabric,after_fabric,change,*,historical_admitted,admitted,
           schedule_budget=4096,access_plans=None,role_budget=4096,access_case_budget=4096,recipe_plans=None):
    require(type(change) is Rechallenge and type(historical_admitted) is tuple
            and type(admitted) is tuple and change in admitted
            and type(change.before) is Inquiry and type(change.after) is Inquiry
            and change.before in historical_admitted and change.after in admitted
            and change.before.alternatives==change.after.alternatives
            and change.before.plan.parent_id==change.after.plan.parent_id
            and change.before.plan.field_scope==change.after.plan.field_scope,
            'unadmitted or changed modeled material alternatives')
    delta=evidence_change(before_fabric,after_fabric)
    require(change.before.plan.snapshot==delta['before'] and change.after.plan.snapshot==delta['after'],
            'unbound evidence change')
    limits=dict(schedule_budget=schedule_budget,access_plans=access_plans,role_budget=role_budget,
                access_case_budget=access_case_budget,recipe_plans=recipe_plans)
    old=screen_material(parent,field,before_fabric,change.before,admitted=historical_admitted,**limits)
    new=screen_material(parent,field,after_fabric,change.after,admitted=admitted,**limits)
    require(_material_identity(old)==_material_identity(new),
            'changed material search or modeled successors; not an evidence-only rechallenge')
    require(evidence_change(before_fabric,after_fabric)==delta,'evidence changed during retained inquiry')
    return dict(change=delta,prior=old,current=new,
        transitions=tuple((a['material_id'],a['material'],b['material'])
            for a,b in zip(old['formations'],new['formations'])),
        selected=None,probability=None,actual_history=None)
