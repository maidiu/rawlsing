"""Actual C106/Field court, independently supplied controlled role receipts."""
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C115_BECOMING_FORMATIONS import Proposal,episode_id,key,canonical,compile_field
from C95_SITUATED_ACCESS_REVISION import Answer
from C121_FORMATION_ACCESS import Binding,Evidence,Plan,prepare,advance
from test_C120_FORMATION_LIFECYCLE import fixture

def setup():
    e,f,edit=fixture()
    other=dict(edit['additions'][0],key='care2',uses={})
    edit['additions'].append(other)
    p=Proposal(episode_id(e),canonical(edit),'controlled model')
    a,_,_,_=compile_field(e,f,p,admitted=(e,p))
    cells=(('care-template',a.rules['care'].at,'provider','worker'),
           ('care-template',a.rules['care'].at,'association','cooperative'))
    bindings=tuple(Binding(k,cells,'independent complete shared role menu') for k in ('care','care2'))
    plan=Plan(episode_id(e),key(p.packet),a.scope,bindings,(),'controlled role model')
    return e,f,p,plan,bindings,cells

def test_shared_role_laws_never_split_grants_and_unknown_remains():
    e,f,p,plan,bindings,cells=setup()
    ad=(e,p,plan,*bindings)
    r=prepare(e,f,p,plan,admitted=ad)
    assert r.state=='COMPLETE_BOUNDED_ROLE_ACCESS_FAMILY'
    assert {law for law,*_ in r.cases}=={(('care',False),('care2',False)),(('care',True),('care2',True))}
    for law,g,*_ in r.cases:
        assert set(g.unknown)==({'care','care2'} if law[0][1] else set())
    assert prepare(e,f,p,plan,admitted=ad,role_budget=1).state=='UNSEARCHED_ROLE_BUDGET'
    with pytest.raises(DiscoveryHold):prepare(e,f,p,replace(plan,scope=('wrong',)),admitted=ad)

def test_evidence_resolves_roles_without_new_activity_or_material_mutation():
    e,f,p,plan,bindings,cells=setup()
    answers=tuple(Answer(*c,True,'controlled receipt '+str(i),'same dated role') for i,c in enumerate(cells))
    evidence=tuple(Evidence(plan.scope,a,'independent modeled correspondence') for a in answers)
    resolved=replace(plan,evidence=evidence);ad=(e,p,resolved,*bindings,*answers,*evidence)
    r=prepare(e,f,p,resolved,admitted=ad);assert len(r.cases)==1
    law,g,*_=r.cases[0];assert not g.unknown and all(v for _,v in law)
    assert g.rules['care'].uses=={'hours':1}
    with pytest.raises(DiscoveryHold):prepare(e,f,p,resolved,admitted=tuple(x for x in ad if x!=answers[0]))
    # A denial of one shared role denies both activities, not an observed occurrence.
    denied=replace(answers[0],available=False);new_e=replace(evidence[0],answer=denied)
    q=replace(resolved,evidence=(new_e,evidence[1]))
    r=prepare(e,f,p,q,admitted=(e,p,q,*bindings,denied,answers[1],new_e,evidence[1]))
    assert len(r.cases)==1 and all(not v for _,v in r.cases[0][0])
    assert not r.cases[0][1]._sat(r.cases[0][1].choices['care'])


def test_hypothetical_denial_conserved_even_with_empty_schedule():
    from C115_BECOMING_FORMATIONS import decode,view
    e,f,p,plan,bindings,cells=setup()
    edit=decode(p.packet);edit['account']='alternative without provision'
    edit['claims']['shared-care']['alternatives']=[]
    q=Proposal(episode_id(e),canonical(edit),'controlled model')
    other,_,_,_=compile_field(e,f,q,admitted=(e,q))
    other_plan=replace(plan,proposal_id=key(q.packet),scope=other.scope)
    r=advance(e,f,(p,q),admitted=(e,p,q,plan,other_plan,*bindings),access_plans=(plan,other_plan))
    assert r.state=='COMPLETE_BOUNDED_MODELED_SUCCESSORS'
    denied=[(x,g) for x,g in r.episodes if all(not v for _,v in x.access_trace[1])]
    assert denied and all(not x.schedule and not x.unresolved and x.access_contingent for x,_ in denied)
    assert all(view(x,g)['access_contingent'] for x,g in denied)
    # The negative role-law assumption remains material even after another
    # ordinary episode with no newly chosen activity.
    x,g=denied[0]
    from C115_BECOMING_FORMATIONS import _episode
    next_x=_episode(g,(),x.origins,x.history,x.assumption_ids,
         {k:(b,p) for k,b,p in x.claims},x.relations,x.lineage,x.roster)
    assert next_x.access_contingent and next_x.history[-2][11]==x.access_trace
