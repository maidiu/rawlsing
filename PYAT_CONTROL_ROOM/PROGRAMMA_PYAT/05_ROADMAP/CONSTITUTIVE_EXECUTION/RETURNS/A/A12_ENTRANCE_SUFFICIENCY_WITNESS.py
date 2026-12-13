"""Detached sourcefree bridge witness; no actual actor or world execution.
PYTHONPATH=<exact #1524 UM_SOROK_ORGANISM_R3> python this_file.py
Uses existing qualification/offer/binding readers with authored fixture inputs.
"""
import json
from um_sorok_organism.historical_parent_bridge import (
    historically_conditioned_entrances, qualify_family_pathways,
    situated_family_pathways, existing_family_binding, family_encounter_evidence,
)
from um_sorok_organism.types import copy, digest


def witness():
    # Identical supplied endpoint. Different explicit hypothetical antecedents.
    def alternative(tag):
        return {'source_ref':'fixture:'+tag,'historical_scope':tag,
                'material_practice_constraints':[{'practice': 'work', 'access': tag}],
                'grade':'AUTHORED_HYPOTHESIS_ONLY'}
    packet={'source_ref':'fixture:instrument','answers':{'q':'same endpoint'},
            'historically_supported_alternatives':[alternative('dependent'),alternative('independent')]}
    h=historically_conditioned_entrances(packet)
    alts=h['historically_supported_alternatives']
    assert len(alts)==2 and alts[0]['candidate_id']!=alts[1]['candidate_id']
    assert all(x['not_identified_respondent_childhood'] for x in alts)
    assert h['survey_conditioning_state']=='SUPPLIED_NOT_INDEPENDENTLY_QUALIFIED'
    assert h['native_PYAT_authority_not_issued_here']
    # Independently authored entrance, no empirical counterfeit.
    bio={'input_kind':'THIN_BIOGRAPHY','source_grade':'EXPLICIT_FICTIONAL_HISTORICAL_INPUT',
         'source_ref':'fixture:biography','biographical_context':{'access':'independent'}}
    independent=historically_conditioned_entrances(bio)
    assert independent['survey_conditioning_state']=='NO_SURVEY_SUPPLIED'
    assert not independent['requires_authorized_PYAT_conditioning']
    def refuses(call, diagnostic):
        try:call()
        except ValueError as exc:assert diagnostic in str(exc),str(exc)
        else:raise AssertionError('expected refusal: '+diagnostic)
    refuses(lambda:historically_conditioned_entrances(dict(bio,answers={'q':'same endpoint'})), 'PARENT_NONSURVEY_ANSWERS_AMBIGUOUS')
    refuses(lambda:historically_conditioned_entrances({'input_kind':'SUPPLIED_SURVEY_CONFIGURATION','answers':{}}), 'PARENT_NO_OBSERVED_INSTRUMENT')
    # Actual family qualification and situated reader; all inputs are authored fixtures,
    # including the purported prior maternal attempt, not simulated events.
    mother={'id':'m','role':'adult','location':'workshop','lived_genesis_episodes':[]}
    other={'id':'o','name':'Other','role':'adult','location':'workshop','forms':{'f':{'content':'independent history'}}}
    world={'clock':10,'positions':{'m':'workshop','o':'workshop'},'sites':{'workshop':{'access':'public'}},'public_history':[]}
    row={'id':'path','source_ref':'fixture:independent_adult','intersection_clock':12,'intersection_site':'workshop',
         'conception_clock':13,'birth_clock':14,'counterpart_id':'o','counterpart_name':'Other',
         'counterpart_packet':None,'child_id':'c','child_name':'Child','prior_shared_effects':'RETAIN_EXISTING_ACTUAL_HISTORY'}
    known={'m':mother,'o':other}
    src=qualify_family_pathways(world,mother,[row],known)
    assert not situated_family_pathways(world,mother,src,known)
    world['clock']=12
    assert not situated_family_pathways(world,mother,src,known)
    mother['lived_genesis_episodes']=[{'actor':'m','clock':11,'actor_felt_attempt':{'action':'fixture'}}]
    offers=situated_family_pathways(world,mother,src,known)
    assert len(offers)==1 and offers[0]['id']=='path'
    assert 'counterpart_packet' not in offers[0] and 'counterpart_id' not in offers[0]
    # Existing independently constructed adult not recreated or overwritten by selection.
    before=digest(other); family=existing_family_binding(world,mother,src,row,known,'fixture-seal',digest(src))
    assert digest(other)==before and family['selected_pathway']['counterpart']=='o'
    assert family['selected_pathway']['prior_shared_effects']=='RETAIN_EXISTING_ACTUAL_HISTORY'
    assert family['not_relationship_household_consent_or_conception']
    assert not family_encounter_evidence(world,family['selected_pathway'])
    # Even a valid earlier event is not a later encounter. A new directed performed act is evidence only.
    world['public_history']=[{'clock':11,'actor':'o','target':'m','action':'CARE','status':'PERFORMED'}]
    assert not family_encounter_evidence(world,family['selected_pathway'])
    world['clock']=13
    world['public_history'].append({'clock':13,'actor':'o','target':'m','action':'CARE','status':'PERFORMED'})
    assert len(family_encounter_evidence(world,family['selected_pathway']))==1
    # A second route with a separately authored fictional adult has no survey dependency.
    fresh=dict(row,id='fresh',counterpart_id='new',counterpart_name='New',counterpart_packet=bio,
               prior_shared_effects='UNMODELED_NO_RETROACTIVE_WRITE')
    world['clock']=10
    new_src=qualify_family_pathways(world,mother,[fresh],known)
    world['clock']=12
    assert len(situated_family_pathways(world,mother,new_src,known))==1
    private=copy(world);private['sites']['workshop']['access']='private'
    assert not situated_family_pathways(private,mother,new_src,known)
    world['clock']=10
    refuses(lambda:qualify_family_pathways(world,mother,[dict(fresh,prior_shared_effects='INVENTED_PAST')],known),'FAMILY_PATHWAY_OVERLAP_OR_IDENTITY')
    return {'scope':'AUTHOR_EXECUTED_EXACT_BRIDGE_AUTHORED_FIXTURES_ONLY',
            'same_endpoint_alternatives':len(alts),'survey_qualification':h['survey_conditioning_state'],
            'independent_input':independent['survey_conditioning_state'],
            'family_offer_before_attempt':0,'family_offer_after_fixture_attempt':len(offers),
            'existing_counterpart_state_unchanged':True,'existing_family_binding_not_relationship':True,
            'earlier_act_encounter_evidence':0,'later_directed_fixture_act_evidence':1,
            'independent_fictional_route_public':1,'independent_fictional_route_private_unadmitted':0,
            'refusals':3,'actor_runtime':'NOT_RUN','actual_PYAT_C6_to_SOROK_adapter':'NOT_RUN',
            'native_rights':False,'history_microevents_reconstructed':False}

if __name__=='__main__':
    print(json.dumps(witness(),sort_keys=True,indent=2))
