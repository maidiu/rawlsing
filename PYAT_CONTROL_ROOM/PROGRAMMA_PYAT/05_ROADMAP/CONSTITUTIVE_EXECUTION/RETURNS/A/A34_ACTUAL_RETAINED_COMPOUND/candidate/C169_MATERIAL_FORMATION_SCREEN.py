"""Challenge independently admitted formation alternatives without a Study.

Uses C115/C121 material owners and the shared C117 material court; no
surrogate survey, empirical law, probability, source grant or selected history.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import Episode, Proposal, episode_id, advance, require, key
from C117_COMPOUND_FORMATION_INQUIRY import (
    validate_material_observations, material_challenge_rows)
from C168_MATERIAL_EVIDENCE_BINDING import Plan, project


@dataclass(frozen=True)
class Inquiry:
    plan: Plan
    alternatives: tuple  # (local name, exact independently admitted Proposal)


def screen_material(parent, field, fabric, inquiry, *, admitted,
                    schedule_budget=4096, access_plans=None, role_budget=4096,
                    access_case_budget=4096, recipe_plans=None):
    require(type(admitted) is tuple and type(inquiry) is Inquiry and inquiry in admitted
            and type(inquiry.plan) is Plan and type(parent) is Episode and parent in admitted
            and inquiry.plan.parent_id==episode_id(parent)
            and inquiry.plan.field_scope==parent.scope==field.scope,
            'unadmitted or stale material inquiry')
    alternatives=inquiry.alternatives
    require(type(alternatives) is tuple and 2<=len(alternatives)<=8
            and all(type(row) is tuple and len(row)==2 for row in alternatives),
            'bounded material alternatives required')
    require(all(type(n) is str and n.strip() and len(n)<=200 and type(p) is Proposal
                and p in admitted and p.warrant and p.parent_id==episode_id(parent)
                for n,p in alternatives), 'invalid or unadmitted material alternative')
    require(len({n for n,p in alternatives})==len({p.packet for n,p in alternatives})==len(alternatives),
            'duplicate material alternative')
    projection=project(fabric,inquiry.plan,admitted=admitted)
    observations=tuple(dict.fromkeys(r.observation for r in projection
        if r.state=='DERIVED_REQUIRES_ADMISSION' and r.observation in admitted))
    observations=validate_material_observations(episode_id(parent),observations,admitted)
    dispositions=tuple((r,'ADMITTED' if r.observation in observations else r.state) for r in projection)
    proposals=tuple(p for n,p in alternatives)
    if access_plans is None:
        material=advance(parent,field,proposals,admitted=admitted,schedule_budget=schedule_budget)
    else:
        from C121_FORMATION_ACCESS import advance as access_advance
        material=access_advance(parent,field,proposals,admitted=admitted,access_plans=access_plans,
            schedule_budget=schedule_budget,role_budget=role_budget,case_budget=access_case_budget)
    if recipe_plans is None:
        recipes=(None,)*len(proposals)
    else:
        from C123_FORMATION_RECIPES import read as recipe_read
        require(type(recipe_plans) is tuple and len(recipe_plans)==len(proposals),
                'incomplete gross recipe challenge')
        recipes=tuple(recipe_read(parent,field,p,plan,admitted=admitted)
                      for p,plan in zip(proposals,recipe_plans))
    formations=material_challenge_rows(material,alternatives,proposals,recipes,observations)
    require(project(fabric,inquiry.plan,admitted=admitted)==projection,
            'material evidence changed during challenge')
    require(inquiry in admitted and parent in admitted and all(p in admitted for p in proposals),
            'material inquiry admission revoked')
    return dict(snapshot=inquiry.plan.snapshot,parent_id=episode_id(parent),
                formations=formations,material=material,observations=observations,
                evidence_dispositions=dispositions,selected=None,probability=None,actual_history=None)
