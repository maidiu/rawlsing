"""HA LXXVIII: actual acquired attention and further developmental standing.

Synthetic receipt histories; not a native world or semantic-policy run.
"""
from copy import deepcopy
from types import SimpleNamespace
from um_sorok_organism.types import stable_id,digest
from um_sorok_organism.cultural_mediation import _reference_ancestry,ACQUIRED,SUSPENDED
from um_sorok_organism.unintended_goods import selected_cross_object_attention_use as use,selected_attention_end_standing as standing

def fixture():
    aid='a';old='old';new='new';speaker='b';loc='home'
    def enc(event,exp,sign,obj):
        return {'id':stable_id('object_experience',{'actor':aid,'event':event,'cue':sign,'object':obj}),
            'actor':aid,'event_ref':event,'experience_ref':exp,'material_object_ref':obj,'perceived_cue_ref':sign,
            'source_kind':'performed_inspect','personally_attempted_operation':'INSPECT'}
    def ep(event,exp,sign,clock,option):
        return {'id':stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':exp}),
            'actor':aid,'event_ref':event,'experience_ref':exp,'actor_felt_attempt':'INSPECT','clock':clock,'location':loc,
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[],
            'selected_practical_option_ref':option,'received_sign_refs':[sign],
            'personally_perceived_sign_sources':[{'cue_ref':sign,'kind':'performed_inspect','source_actor':aid}]}
    d={'id':stable_id('personally_heard_object_reference',{'actor':aid,'event':'d','cue':'voice','object':old}),
        'actor':aid,'event_ref':'d','experience_ref':'xd','object_ref':old,'received_public_sign_ref':'voice',
        'heard_source_actor':speaker,'clock':1,'public_sound_actually_heard':True,'object_materially_present':True}
    first=enc('i','xi','si',old);later=enc('j','xj','sj',new)
    r={'id':stable_id('situated_public_object_reference',{'actor':aid,'demonstration':d['id'],'investigation':'i','object':old}),
        'actor':aid,'object_ref':old,'origin_clock':2,'source_event_refs':['d','i'],'source_demonstration_ref':d['id'],
        'source_investigation_ref':'si','particular_speaker_ref':speaker,'location':loc,'status':ACQUIRED}
    p={'event':'j','experience_ref':'xj','own_action':'INSPECT','practical_option_ref':'oj',
        'purpose_status':'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE','received_cue_refs':['sj']}
    a={'id':aid,'cultural_reference_practices':[r],'cultural_demonstrations':[d],'object_encounters':[first,later],
        'evidence_paths':[{'event':'d','experience_ref':'xd','received_cue_refs':['voice']},
            {'event':'i','experience_ref':'xi','own_action':'INSPECT','practical_option_ref':'oi','received_cue_refs':['si']},p],
        'lived_genesis_episodes':[ep('i','xi','si',2,'oi'),ep('j','xj','sj',4,'oj')],
        'participation_history':[{'actor':aid,'event_ref':'j','experience_ref':'xj','own_attempted_operation':'INSPECT','own_status':'PERFORMED'}]}
    anc=_reference_ancestry(a,aid,r['id'],3)
    if anc is None:raise RuntimeError('fixture ancestry')
    nom={'actor':aid,'as_of_clock':3,'location':loc,'source_practice_ref':r['id'],'source_demonstration_ref':d['id'],
         'source_exercised_encounter_ref':first['id'],'earlier_material_object_ref':old,'new_material_object_ref':new,
         'current_making_sign_ref':'made','current_visible_object_cue_ref':'present','particular_other_ref':speaker,'source_ancestry':anc}
    p['selected_cross_object_attention_analytic_only']={**nom,'recruitment_ref':stable_id('cross_object_attention',nom),
        'kind':'ACQUIRED_SOCIAL_ATTENTION_RECRUITED_ACROSS_OBJECTS','not_actual_attention_or_material_permission':True}
    return a

def read(a):return use(a,'j','xj','new','sj')


def run():
    checks=0
    def ck(v,label):
        nonlocal checks
        if not v:raise RuntimeError(label)
        checks+=1
    a=fixture();before=deepcopy(a);u=read(a);ck(u is not None,'actual use');ck(a==before,'nonmutation')
    b={'source_practice_ref':u['source_practice_ref'],'relation_kind':'POSSIBLE_REFUNCTIONING_OF_ACQUIRED_ATTENTION',
        'origin_event_ref':'j','source_cue_ref':'sj','world_material_object_ref':'new',
        'current_encounter_ref':u['actual_inspection']['encounter_ref'],'selected_attention_use':u}
    b['id']=stable_id('cross_object_significance',b)
    end={'origin_event':'j','experience_ref':'xj','actor_perceived_cue_ref':'sj','origin_material_object_ref':'new','incidental_object_end_basis':b}
    ck(standing(a,end),'standing');ck(standing(SimpleNamespace(actor='a',**{k:v for k,v in a.items() if k!='id'}),end),'constitution view');ck(standing(a,{}),'legacy unchanged')
    cuts=[('missing acquisition',lambda x:x.update(cultural_reference_practices=[])),
          ('missing demonstration',lambda x:x.update(cultural_demonstrations=[])),
          ('missing old object encounter',lambda x:x['object_encounters'].pop(0)),
          ('missing new object encounter',lambda x:x['object_encounters'].pop()),
          ('source hearing path cut',lambda x:x['evidence_paths'][0].update(received_cue_refs=[])),
          ('old inspection path cut',lambda x:x['evidence_paths'][1].update(received_cue_refs=[])),
          ('old perceived sign cut',lambda x:x['lived_genesis_episodes'][0].update(personally_perceived_sign_sources=[])),
          ('later episode cut',lambda x:x['lived_genesis_episodes'].pop()),
          ('later personal sign cut',lambda x:x['lived_genesis_episodes'][-1].update(received_sign_refs=[])),
          ('later path cut',lambda x:x['evidence_paths'][-1].update(received_cue_refs=[])),
          ('not performed',lambda x:x['participation_history'][0].update(own_status='BLOCKED')),
          ('requested not chosen',lambda x:x['lived_genesis_episodes'][-1].update(selection_source='REQUESTED_CONTROL')),
          ('unrelated option',lambda x:x['lived_genesis_episodes'][-1].update(selected_practical_option_ref='different')),
          ('trial not independent',lambda x:x['lived_genesis_episodes'][-1].update(selected_possible_end_trial_ref='trial')),
          ('nomination omitted',lambda x:x['evidence_paths'][-1].pop('selected_cross_object_attention_analytic_only')),
          ('nomination forged',lambda x:x['evidence_paths'][-1]['selected_cross_object_attention_analytic_only'].update(recruitment_ref='fake')),
          ('original meaning changed',lambda x:x['cultural_reference_practices'][0].update(extra='changed')),
          ('foreign speaker',lambda x:x['cultural_demonstrations'][0].update(heard_source_actor='c')),
          ('duplicate acquisition',lambda x:x['cultural_reference_practices'].append(deepcopy(x['cultural_reference_practices'][0]))),
          ('duplicate path',lambda x:x['evidence_paths'].append(deepcopy(x['evidence_paths'][-1]))),
          ('duplicate encounter',lambda x:x['object_encounters'].append(deepcopy(x['object_encounters'][-1]))),
          ('different present site',lambda x:x['lived_genesis_episodes'][-1].update(location='away'))]
    for label,cut in cuts:
        z=deepcopy(a);cut(z);ck(read(z) is None,label);ck(not standing(z,end),'standing '+label);ck(standing(a,end),'restored '+label)
    z=deepcopy(a);z['cultural_reference_practices'][0].update(status=SUSPENDED,revisions=[{'mode':'SUSPEND'}]);ck(read(z)==u,'later suspension does not erase earlier use');ck(standing(z,end),'suspension standing')
    for field,value in [('origin_event','wrong'),('experience_ref','wrong'),('actor_perceived_cue_ref','wrong'),('origin_material_object_ref','wrong')]:
        ck(not standing(a,{**end,field:value}),'end identity '+field)
    z=deepcopy(end);z['incidental_object_end_basis']['selected_attention_use']['nomination_digest']='fake';ck(not standing(a,z),'changed source digest')
    ck(use(a,'j','xj','other','sj') is None,'wrong object');ck(use(a,'j','xj','new','bad') is None,'wrong sign')
    ck(a==before,'final nonmutation')
    print(checks,'explicit checks PASS')
    return checks


def test_selected_attention():
    if run()!=81:raise RuntimeError('missing check')

if __name__=='__main__':test_selected_attention()
