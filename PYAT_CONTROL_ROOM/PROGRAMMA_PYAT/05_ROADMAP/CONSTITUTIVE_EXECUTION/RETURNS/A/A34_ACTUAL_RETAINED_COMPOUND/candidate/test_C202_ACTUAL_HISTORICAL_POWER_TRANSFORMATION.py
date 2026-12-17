"""Actual C124 successive-formation power comparison. NOT_RUN by author."""
from dataclasses import replace
from C115_BECOMING_FORMATIONS import Proposal,canonical,episode_id
from C124_FORWARD_RECIPIENT import Stage,replay
from C198_COLLECTIVE_REPRODUCTION_POWER import Condition,Target,Inquiry
from C199_SELECTIVE_COLLECTIVE_POWER import Contest,InquiryPair
from C202_HISTORICAL_POWER_TRANSFORMATION import ControllerAxis,ContestAxis,TransitionInquiry,read
from test_C124_FORWARD_RECIPIENT import material


def transition_fixture():
    h,ad,_=material(resolved=True)
    _,pairs=replay(h,admitted=ad)
    parent,field=next((e,f) for e,f in pairs if 'work-care' in e.attained)
    pid=episode_id(parent)
    names={k:k+'-next' for k in field.rules}
    first=min(a.at for a in field.rules.values())
    additions=[]
    for k,a in field.rules.items():
        additions.append(dict(key=names[k],offset=a.at-first,parties=list(a.parties),
            veto=['worker'] if k=='labor' else [],uses={},yields=dict(a.yields) if k=='labor' else {},
            requires={},burdens=dict(a.burdens),excludes=[names[x] for x in a.excludes]))
    claims={k:dict(bearer=b,alternatives=[[names[x] for x in course] for course in courses])
            for k,b,courses in parent.claims}
    relations=[dict(key=k,kind=kind,bearers=list(bearers),controllers=['worker'],
                    activities=[names[x] for x in acts],resources=list(resources))
               for k,kind,bearers,controllers,acts,resources in parent.relations]
    lineage=[dict(before=[r[0]],after=[r[0]],account='generated continuing relation') for r in parent.relations]
    edit=dict(account='generated reorganization: care no longer consumes labor voucher; worker veto on labor',
              carry=[],retire=list(field.rules),additions=additions,new_resources=[],claims=claims,
              trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},repetitions={},
                           needs_met=[],needs_unmet=[],relations_exercised=[]),relations=relations,lineage=lineage)
    proposal=Proposal(pid,canonical(edit),'independent generated alternative')
    # C115 requires plural distinct modeled alternatives in a stage; retain
    # the same reorganized field under a second explicitly distinct proposal.
    proposal2=Proposal(pid,canonical(dict(edit,account='generated reorganization alternative two')),
                       'independent generated second alternative')
    stage=Stage(pid,(proposal,proposal2))
    successor=replace(h,stages=(*h.stages,stage))
    a=Condition('attained',None,'CONTAINS_ALL',(canonical('work-care'),),'generated joint target')
    b=Condition('attained',None,'CONTAINS_ALL',(canonical('child'),),'generated protected target')
    t=Target('work-care',((a,),),'generated opposed target')
    u=Target('child',((b,),),'generated protected target')
    q=Inquiry(h,(t,u),'generated collective inquiry')
    nq=replace(q,history=successor)
    c=Contest(t.name,u.name,'generated selective inquiry')
    before=InquiryPair(q,(c,),'generated predecessor power')
    after=InquiryPair(nq,(c,),'generated successor power')
    axis=ControllerAxis('worker',None,'worker','generated new veto channel, not a new bearer')
    ca=ContestAxis(c,c,'generated exact continuing target meanings')
    transition=TransitionInquiry(before,after,pid,(axis,),(ca,),'generated historical transformation')
    ad=(*ad,parent,proposal,proposal2,stage,successor,a,b,t,u,q,nq,c,before,after,axis,ca,transition)
    return transition,ad


def test_actual_new_selective_power_after_reorganization_of_material_practices():
    transition,ad=transition_fixture()
    x=read(transition,admitted=ad)
    assert x['groups']
    tier=dict(x['groups'][0]['contests'][0]['tiers'])['all_modeled']
    assert tier['relation']=='EXPANDED'
    assert tuple(r['mapped'] for r in tier['gains']['distinctive'])==(('worker',),)
    assert x['selected'] is x['actual_history'] is x['probability'] is None
