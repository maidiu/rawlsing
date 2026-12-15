"""HA LXXIX: earlier actually used cultural attention as further formation source.

Synthetic receipts; exact incumbent ancestry, occurrence and formation-use
readers. No actual native world or semantic-policy execution asserted.
"""
from copy import deepcopy
from types import SimpleNamespace
import unittest
from test_ha_lxxviii_selected_attention import fixture
from um_sorok_organism.types import stable_id,digest
from um_sorok_organism.cultural_mediation import (
    exercised_cross_object_inquiry_sources,exercised_cultural_inquiry_sources,
    possible_exercised_cultural_inquiry_sources,exercised_cultural_inquiry_uses_standing,SUSPENDED)


def receiving():
    a=fixture()
    a['object_encounters'][0]['received_public_description']='earlier received description'
    # Original description participates in original ancestry, so qualify at
    # the original choice rather than manufacture a later historical change.
    from um_sorok_organism.cultural_mediation import _reference_ancestry
    n=a['evidence_paths'][-1]['selected_cross_object_attention_analytic_only']
    n['source_ancestry']=_reference_ancestry(a,'a',n['source_practice_ref'],3)
    keys=('actor','as_of_clock','location','source_practice_ref','source_demonstration_ref',
        'source_exercised_encounter_ref','earlier_material_object_ref','new_material_object_ref',
        'current_making_sign_ref','current_visible_object_cue_ref','particular_other_ref','source_ancestry')
    n['recruitment_ref']=stable_id('cross_object_attention',{k:n[k] for k in keys})
    a['object_encounters'][-1]['received_public_description']='later received description'
    e={'id':stable_id('personally_lived_genesis_episode',{'actor':'a','event':'k','experience':'xk'}),
        'actor':'a','event_ref':'k','experience_ref':'xk','clock':7,'location':'home','actor_felt_attempt':'PRACTICE',
        'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_practical_option_ref':'ok',
        'selected_project_refs':[],'received_sign_refs':['sk'],
        'personally_perceived_sign_sources':[{'cue_ref':'sk','kind':'performed_practice','source_actor':'a'}]}
    a['lived_genesis_episodes'].append(e)
    a['evidence_paths'].append({'event':'k','experience_ref':'xk','own_action':'PRACTICE','practical_option_ref':'ok','received_cue_refs':['sk']})
    a['participation_history'].append({'actor':'a','event_ref':'k','experience_ref':'xk','own_attempted_operation':'PRACTICE','own_status':'PERFORMED'})
    exp={'actor':'a','ref':'xk','clock':7,'location':'home','own_action':'PRACTICE','status':'PERFORMED',
        'participated':True,'own_practical_selection':{'status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','option_id':'ok'}}
    return a,exp


def court():
    count=0
    def ck(v,label):
        nonlocal count
        if not v:raise RuntimeError(label)
        count+=1
    a,e=receiving();before=deepcopy(a)
    def read(x):return exercised_cross_object_inquiry_sources(x,'home',7)
    def offer(x,exp=e):return possible_exercised_cultural_inquiry_sources(x,exp,'k')
    rows=read(a);ck(len(rows)==1,'exact source');u=rows[0]
    ck(u['object_ref']=='new' and u['earlier_object_ref']=='old','distinct objects')
    ck(u['earlier_received_description']=='earlier received description','prior description')
    ck(u['exercised_received_description']=='later received description','actual use description')
    ck(exercised_cultural_inquiry_sources(a,'home',7)==rows,'common reader')
    ck(offer(a)==rows,'later receiving act, no original Other or object present')
    f={'event':'k','experience_ref':'xk','received_signs':[{'ref':'sk'}],
        'prior_episodes':[{'ref':u['episode_ref']}],'exercised_cultural_inquiry_source_ref':u['id'],
        'exercised_cultural_inquiry_use':deepcopy(u)}
    ck(exercised_cultural_inquiry_uses_standing(a,f),'formation standing')
    ck(exercised_cultural_inquiry_uses_standing(SimpleNamespace(actor='a',**{k:v for k,v in a.items() if k!='id'}),f),'constitution view')
    ck(not exercised_cross_object_inquiry_sources(a,'home',4),'strict time')
    ck(not exercised_cross_object_inquiry_sources(a,'away',7),'local receiving')
    ck(not exercised_cross_object_inquiry_sources(a,'home',7,['not-episode']),'exact requested episode')
    ck(exercised_cross_object_inquiry_sources(a,'home',7,[u['episode_ref']])==rows,'requested episode')
    for label,cut in (
        ('original practice',lambda z:z.update(cultural_reference_practices=[])),
        ('original hearing',lambda z:z['evidence_paths'][0].update(received_cue_refs=[])),
        ('original inquiry',lambda z:z['object_encounters'].pop(0)),
        ('source selection',lambda z:z['evidence_paths'][2].pop('selected_cross_object_attention_analytic_only')),
        ('source sign',lambda z:z['lived_genesis_episodes'][1].update(personally_perceived_sign_sources=[])),
        ('foreign sign',lambda z:z['lived_genesis_episodes'][1]['personally_perceived_sign_sources'][0].update(source_actor='b')),
        ('source exercise',lambda z:z['participation_history'][0].update(own_status='BLOCKED')),
        ('source episode',lambda z:z['lived_genesis_episodes'].pop(1)),
        ('selected option',lambda z:z['evidence_paths'][2].update(practical_option_ref='wrong')),
        ('source encounter',lambda z:z['object_encounters'].pop()),
        ('duplicate path',lambda z:z['evidence_paths'].append(deepcopy(z['evidence_paths'][2]))),
        ('source site',lambda z:z['lived_genesis_episodes'][1].update(location='away'))):
        z=deepcopy(a);cut(z);ck(read(z)==[],label);ck(offer(z)==[],'offer '+label)
        ck(not exercised_cultural_inquiry_uses_standing(z,f),'standing '+label)
        ck(offer(a)==rows and exercised_cultural_inquiry_uses_standing(a,f),'restoration '+label)
    z=deepcopy(a);z['object_encounters'][-1]['received_public_description']='changed historical receipt'
    ck(read(z)!=rows and bool(read(z)),'different retained substance')
    ck(not exercised_cultural_inquiry_uses_standing(z,f),'old formation not rewritten')
    z=deepcopy(a);z['cultural_reference_practices'][0].update(status=SUSPENDED,revisions=[{'mode':'SUSPEND'}])
    ck(read(z)==rows and exercised_cultural_inquiry_uses_standing(z,f),'later suspension not erasure')
    for cut in (lambda z:z['participation_history'][-1].update(own_status='BLOCKED'),
                lambda z:z['evidence_paths'][-1].update(received_cue_refs=[]),
                lambda z:z['evidence_paths'][-1].update(practical_option_ref='unrelated'),
                lambda z:z['lived_genesis_episodes'][-1].update(selection_source='REQUESTED_CONTROL')):
        z=deepcopy(a);cut(z);ck(read(z)==rows,'earlier source intact')
        ck(offer(z)==[] and not exercised_cultural_inquiry_uses_standing(z,f),'receiving act cut')
    for field,val in (('own_action','WAIT'),('own_action','INSPECT'),('status','BLOCKED'),('actor','b')):
        ck(not offer(a,{**e,field:val}),'ineligible receiving '+field+val)
    ck(a==before,'nonmutation')
    return count


def mixed():
    a,e=receiving();ref=a['cultural_reference_practices'][0]['id'];actor=a['id']
    from um_sorok_organism.cultural_mediation import _reference_ancestry
    anc=_reference_ancestry(a,actor,ref,5);option=stable_id('culturally_acquired_object_inquiry',{'actor':actor,'clock':5,'reference':ref})
    ev='l';ex='xl';sign='sl';obj='old'
    p={'event':ev,'experience_ref':ex,'own_action':'INSPECT','practical_option_ref':option,'received_cue_refs':[sign],
       'selected_cultural_inquiry_analytic_only':{'actor':actor,'reference_ref':ref,'as_of_clock':5,'option_ref':option,
            'received_sign_ref':sign,**anc,'not_choice_reason_or_self_knowledge':True}}
    ep={'id':stable_id('personally_lived_genesis_episode',{'actor':actor,'event':ev,'experience':ex}),
        'actor':actor,'event_ref':ev,'experience_ref':ex,'actor_felt_attempt':'INSPECT','clock':6,'location':'home',
        'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[],
        'selected_practical_option_ref':option,'received_sign_refs':[sign],
        'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_inspect','source_actor':actor}]}
    enc={'id':stable_id('object_experience',{'actor':actor,'event':ev,'cue':sign,'object':obj}),
        'actor':actor,'event_ref':ev,'experience_ref':ex,'material_object_ref':obj,'perceived_cue_ref':sign,
        'source_kind':'performed_inspect','personally_attempted_operation':'INSPECT'}
    a['evidence_paths'].append(p);a['lived_genesis_episodes'].append(ep);a['object_encounters'].append(enc)
    a['participation_history'].append({'actor':actor,'event_ref':ev,'experience_ref':ex,'own_attempted_operation':'INSPECT','own_status':'PERFORMED'})
    def offer(z):return possible_exercised_cultural_inquiry_sources(z,e,'k')
    n=0
    def ck(v,label):
        nonlocal n
        if not v:raise RuntimeError(label)
        n+=1
    before=deepcopy(a);rows=offer(a);ck(len(rows)==2,'two routes');ck(rows[0]['object_ref']=='old','newest direct source first')
    ck(rows[1]['object_ref']=='new' and rows[1]['source_kind']=='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION','typed alternate')
    ck(rows[0]['reference_ref']==rows[1]['reference_ref'] and rows[0]['id']!=rows[1]['id'],'same acquisition distinct use')
    z=deepcopy(a);z['evidence_paths'][-1].pop('selected_cultural_inquiry_analytic_only');ck(offer(z)==[rows[1]],'direct cut')
    z=deepcopy(a);z['evidence_paths'][2].pop('selected_cross_object_attention_analytic_only');ck(offer(z)==[rows[0]],'cross cut')
    z=deepcopy(a);z['evidence_paths'][-1].pop('selected_cultural_inquiry_analytic_only');z['evidence_paths'][2].pop('selected_cross_object_attention_analytic_only');ck(not offer(z),'both cuts')
    ck(offer(a)==rows and a==before,'restoration and nonmutation')
    return n


class CrossObjectFormation(unittest.TestCase):
    def test_actual_historical_source(self):
        self.assertEqual(court(),76)

    def test_distinct_exercised_routes(self):
        self.assertEqual(mixed(),8)

if __name__=='__main__':print(court(),'explicit checks PASS')
