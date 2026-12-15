"""MINE-A: prior actual nourishment and care, dependent travel, independent cultural act,
and actor-local developmental offer discrimination. H267 exact derivative, no owner edits.
Controlled action and semantic policies are not autonomous actor inference.
"""
import hashlib,json
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h39_m2_dependent_mobility import mobility_world
from test_h37_m2_food_production_household import semantic
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_occasions import (DROP_IN_POLICY,OPEN_ROSTER_POLICY,drop_in_ref,occasion_terms,
    feasible_cultural_contact_after_dependent_arrival,actual_cultural_contact_after_dependent_arrival,
    read_lived_cultural_contact_after_dependent_arrival)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def gitblob(path):
    b=Path(path).read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
if gitblob("tests/test_h267_dependent_cultural_contact.py")!="82b375415cd954dce61348eea39abbb7a149af12":raise ValueError("H267_SOURCE_PIN")
if gitblob("tests/test_h39_m2_dependent_mobility.py")!="d4734db0be8b0929336a376a1eaeb4d68eed4334":raise ValueError("H39_SOURCE_PIN")

class DependentCulturalContact(unittest.TestCase):
    def test_same_other_singing_distinct_child_material_arrival_and_personal_reception(self):
        contrast=[]
        for mode in ('audible','audible_decline','blocked_sound','route_denied'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                db=str(Path(d)/'life');ctl={'phase':'feed','offers':[]}
                def model(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        if ctl['phase']=='later' and p['actor']['id']=='nadia':
                            options=[q for q in p['practical_options'] if q['operation']=='ORIENT' and q.get('project_id')=='listen-again']
                            ctl['later_options']=deepcopy(options)
                            if options:return {'task':task,'practical_option_id':options[0]['option_id']}
                        return {'task':task,'action':'REFUSE' if p.get('requesting_actor') else 'WAIT'}
                    self.assertEqual(task,'development')
                    if p['actor']['id']=='nadia':
                        rows=p.get('historically_possible_lived_affects',[])
                        own=p.get('experience',{}).get('own_action')
                        if (ctl['phase'],own) in (('feed','RECEIVED_FEEDING'),('care','RECEIVED_CARE')):
                            bases=[q for q in rows if q['source_kind']=='RECEIVED_PARTICULAR_CARE']
                            self.assertEqual(len(bases),1)
                            return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':bases[0],
                                'affect_name':'particular prior bodily encounter '+ctl['phase'],
                                'personal_sense':'This actual particular encounter can bear its own significance.',
                                'course_orientation':'WITHHOLD' if ctl['phase']=='feed' else 'APPROACH'}]}
                        if ctl['phase'] in ('song','orient'):
                            ctl['offers'].append({'phase':ctl['phase'],'own_action':own,
                                'clock':p.get('clock'),'experience_ref':p.get('experience',{}).get('ref'),
                                'perceived_cues':p.get('experience',{}).get('perceived_cues',[]),
                                'lived_affects':rows,
                                'offer_counts':{k:len(v) for k,v in p.items() if k.startswith('historically_possible') and isinstance(v,list) and v}})
                        if ctl['phase']=='orient' and ctl.get('child_source') and (mode=='audible' or ctl.get('forge')):
                            exp=p['experience']
                            sign,=[q for q in exp['perceived_cues'] if q.get('kind')=='performed_orient' and q.get('source_actor')=='nadia']
                            presence,=[q for q in exp['perceived_cues'] if q.get('kind')=='coactor_present' and q.get('source_actor')=='neighbor']
                            return {'task':task,'candidates':[{'kind':'ADD_FORM',
                                'formation_basis':{'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']],
                                    'prior_episode_refs':['invented-episode'] if ctl.get('forge') else [ctl['child_source']],
                                    'source_form_refs':[], 'retain_named_prior_episode_witnesses':True, 'retain_current_receipt_witness':True},
                                'form':{'id':'listen-again-form','kind':'MEDIATOR','content':'This earlier received expression becomes a particular possibility for renewed attention.',
                                    'cues':['neighbor'],'enables':['ORIENT'],'scope':{'locations':['workshop']}},
                                'new_undertaking':{'id':'listen-again','object':'Return to this expressive presence',
                                    'motive':'Renewed attention toward an experienced possibility, not inferred conscious reason',
                                    'means':['ORIENT'],'priority':.7}}]}
                    return {'task':task,'candidates':[]}
                svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w,people=mobility_world()
                    if mode=='route_denied':w['ordinary_route_network']['edges'][0]['modes']=['ACTOR','HUMAN']
                    sound='blocked' if mode=='blocked_sound' else 'audible'
                    w['sites']['workshop']['ordinary_environment']={'source_ref':'independent workshop acoustics',
                        'origin_clock':0,'phases':[{'ticks':20,'light':'lit','sound_path':sound},
                           {'ticks':20,'light':'dark','sound_path':'audible' if sound=='blocked' else 'blocked'}]}
                    p={'id':'free-song','policy':DROP_IN_POLICY,'source_ref':'fictional open singing',
                       'site':'workshop','activity':'SING','participants':[],'places':2,'start':1,'end':20,
                       'eligibility_policy':OPEN_ROSTER_POLICY,'public_notice_ref':'song-notice'}
                    w['ordinary_occasion_charters']={p['id']:p}
                    w['public_notices'].append({'id':'song-notice','location':'workshop','public':True,
                        'effective_from':0,'effective_until':20,'public_text':'A free singing occasion.',
                        'ordinary_occasion_terms':occasion_terms(p)})
                    r.ledger.initialize(w,people)
                    def world():return r.ledger.world()[1]
                    self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                    ctl['phase']='care'
                    self.assertEqual(r.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
                    ctl['phase']='quiet'
                    self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                    child=r.ledger.actor('nadia')[1]
                    roots=[f for f in child['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE']
                    self.assertEqual({f['lived_affect']['course_orientation'] for f in roots},{'APPROACH','WITHHOLD'})
                    self.assertEqual(len(roots),2)
                    root_ids={f['id'] for f in roots}
                    for f in roots:self.assertTrue(lived_affect_standing(materialize(child,world()),f))
                    result=r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')
                    self.assertEqual(result['status'],'BLOCKED' if mode=='route_denied' else 'PERFORMED')
                    w=world();crossing=w['ordinary_mobility_history'][-1]['id'] if mode!='route_denied' else 'absent'
                    def opening(w,actors):return feasible_cultural_contact_after_dependent_arrival(
                        w,actors,'workshop','nadia','neighbor',crossing,'free-song','SING',4)
                    q={'kind':'DEPENDENT_ARRIVAL_OTHER_CULTURAL_OPENING','child_ref':'nadia','other_ref':'neighbor',
                       'crossing_ref':crossing,'program_ref':'free-song','activity':'SING','max_crossing_gap':4}
                    notice={'offer_id':'arrival-opportunity','at_world_clock':w['clock'],'location':'workshop',
                       'kind':'ordinary_contact','tags':['ordinary'],'description':'An ordinary song may be heard.',
                       'required_actor_locations':{},'required_context':[q]}
                    snap=(r.ledger.world(),r.ledger.actors())
                    self.assertEqual(opening(w,snap[1]) is not None,mode!='route_denied')
                    self.assertEqual(qualify_contingent_world_notice(w,snap[1],notice)['status'],
                        'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED' if mode=='route_denied' else 'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    window=drop_in_ref('free-song')
                    ctl['phase']='song'
                    self.assertEqual(r.step('neighbor',requested_action='SING',object_ref=window)['status'],'PERFORMED')
                    w=world()
                    def actual(w):return actual_cultural_contact_after_dependent_arrival(w,'nadia','neighbor',
                        crossing,'free-song',window,4)
                    def lived():return read_lived_cultural_contact_after_dependent_arrival(r.ledger,'nadia','neighbor',
                        crossing,'free-song',window,4)
                    basis=actual(w);received=lived()
                    ctl['phase']='orient'
                    contact=received.get('own_received_cultural_contact') if received else None
                    self.assertEqual(bool(contact),mode.startswith('audible'))
                    ctl['child_source']=None
                    if contact:
                        eps=[e for e in r.ledger.actor('nadia')[1]['lived_genesis_episodes']
                            if e['experience_ref']==contact['own_experience_ref'] and
                            any(q.get('source_actor')=='neighbor' and q.get('kind')=='performed_sing'
                                for q in e.get('personally_perceived_sign_sources',[]))]
                        child_at_contact=r.ledger.actor('nadia')[1]
                        print('MINE_CULTURAL_SOURCE_DIAGNOSTIC',json.dumps({
                            'mode':mode,'contact':contact,
                            'same_experience_episodes':[e for e in child_at_contact['lived_genesis_episodes'] if e.get('experience_ref')==contact['own_experience_ref']],
                            'all_episode_refs':[(e.get('id'),e.get('experience_ref'),e.get('personally_perceived_sign_sources')) for e in child_at_contact['lived_genesis_episodes']],
                            'same_experience_paths':[e for e in child_at_contact['evidence_paths'] if e.get('experience_ref')==contact['own_experience_ref']]},sort_keys=True),flush=True)
                        self.assertLessEqual(len(eps),1)
                        if eps:ctl['child_source']=eps[0]['id']
                    pre=hashlib.sha256(json.dumps(w,sort_keys=True).encode()).hexdigest()
                    if mode=='audible' and ctl['child_source']:
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        ctl['forge']=True
                        with self.assertRaises(InvalidDevelopment):r.step('nadia',requested_action='ORIENT')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                        ctl['forge']=False
                    x=r.step('nadia',requested_action='ORIENT')
                    self.assertEqual(x['status'],'PERFORMED')
                    child=r.ledger.actor('nadia')[1];w=world()
                    forms=child['forms']
                    self.assertTrue(root_ids<=set(forms))
                    for f in roots:self.assertTrue(lived_affect_standing(materialize(child,w),f))
                    active={q['id'] for q in compose(materialize(child,w),actor_access(child,w)).recruited}
                    print('MINE_WIDER_CULTURAL_CONTACT',json.dumps({'mode':mode,
                        'received':bool(received and received.get('own_received_cultural_contact')),
                        'objective_course':bool(basis),'prior_affects_standing':sorted(root_ids),
                        'prior_affects_recruited':sorted(root_ids&active),
                        'child_location':child['location'],'orientation_status':x['status'],
                        'development_packets':ctl['offers']},sort_keys=True),flush=True)
                    formed='listen-again-form' in child['forms']
                    self.assertEqual(formed,mode=='audible' and bool(ctl['child_source']))
                    if formed:
                        form=child['forms']['listen-again-form']
                        self.assertTrue(historical_form_standing(child,form))
                        bad=deepcopy(child)
                        bad['lived_genesis_episodes']=[e for e in bad['lived_genesis_episodes'] if e['id']!=ctl['child_source']]
                        self.assertFalse(historical_form_standing(bad,form))
                        for f in roots:self.assertTrue(lived_affect_standing(materialize(bad,w),f))
                    checkpoint=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    r.close();r=ConstitutiveRuntime(db,semantic=svc)
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),checkpoint)
                    ctl['phase']='later';later=r.step('nadia')
                    self.assertEqual((later['attempt'],later['status']),('ORIENT' if formed else 'WAIT','PERFORMED'))
                    self.assertEqual(bool(ctl['later_options']),formed)
                    w=world()
                    row={'mode':mode,'preworld':pre,'qualified_source':ctl['child_source'],
                        'formation':formed,'later_attempt':later['attempt'],'later_status':later['status'],
                        'later_options':ctl['later_options'],'forged_episode_refused_atomically':mode=='audible' and bool(ctl['child_source'])}
                    contrast.append(row)
                    print('MINE_CULTURAL_FORMATION_CONTINUATION',json.dumps(row,sort_keys=True),flush=True)
                    ctl['phase']='quiet'
                    if mode=='route_denied':
                        self.assertIsNone(basis);self.assertIsNone(received)
                    else:
                        self.assertEqual(received['actual_material_course_analyst_only'],basis)
                        self.assertEqual(received['own_received_cultural_contact'] is not None,mode.startswith('audible'))
                        self.assertEqual(received['own_transport_receipt']['actor'],'nadia')
                        self.assertIsNotNone(received['own_transport_receipt']['own_participated_receipt_ref'])
                        self.assertFalse(any(e['actor']=='nadia' and e['action'] in ('MOVE','SING') for e in w['public_history']))
                        self.assertIsNone(actual_cultural_contact_after_dependent_arrival(w,'nadia','father',
                            crossing,'free-song',window,4))
                        self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                        w=world();self.assertEqual(actual(w),basis)
                        self.assertIsNone(opening(w,r.ledger.actors()))
                        self.assertEqual(lived()['own_received_cultural_contact'],received['own_received_cultural_contact'])
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                    final=lived()
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertEqual(lived(),final);self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(contrast[0]['preworld'],contrast[1]['preworld'])
        self.assertEqual([x['later_attempt'] for x in contrast],['ORIENT' if contrast[0]['qualified_source'] else 'WAIT','WAIT','WAIT','WAIT'])

class HouseholdAdultCulturalRecurrence(unittest.TestCase):
    """H429's native passive-reception memory route in actual shared household life.
    No child maturation or memory is assigned. Mother retains independent activity.
    """
    MODEL_DECISIONS=json.loads("{\"maternal_cultural_development\":{\"packet_sha256\":\"ea28f1ac85ce6a53a90d5c3537235f430d49b5c11b98986e470195bdac134b21\",\"proposal\":{\"task\":\"development\",\"candidates\":[{\"kind\":\"MEMORY\",\"received_event_memory_ref\":\"cue_12d55d791fd12f33\",\"content\":\"Hearing the neighbor sing in the workshop stays with me as a possibility of singing myself, alongside the ordinary work of looking after things.\",\"cue_terms\":[\"sing\"]}]}},\"maternal_cultural_action\":{\"packet_sha256\":\"477366052a0da212cf5138123d50ce4c07dde208d07fc5f85514ef09f56981ce\",\"proposal\":{\"task\":\"actor_attempt\",\"practical_option_id\":\"received_singing_memory_course_c55aaa3a5b7c3710\"}},\"child_cultural_setting_action\":{\"packet_sha256\":\"e582d5f130f605cd94690dfed5b584fc7e666965952f9d0975ce74659ea52a0f\",\"proposal\":{\"task\":\"actor_attempt\",\"practical_option_id\":\"practical_option_7982af888134b4dc\"}},\"child_cultural_setting_development\":{\"packet_sha256\":\"ba53847432c565f6fc8893c2d8f1de6d689a8e585d6224617cf7167f3aee0927\",\"proposal\":{\"task\":\"development\",\"candidates\":[{\"kind\":\"ACQUIRE_ACTIVITY_AFFECT\",\"basis\":{\"actor\":\"nadia\",\"clock\":12,\"cue_terms\":[\"nonverbal_signal\",\"performed_signal\",\"signal\"],\"current_cue_ref\":\"cue_3e81410ecd2a3163\",\"current_event_ref\":\"objective_f023057a561c29c2\",\"current_experience_ref\":\"experience_15f2bf9692f857fa\",\"episode_digest\":\"f1342f6b8edb946ac162cc966d57ccca79612649c2f6a5c687004eabd9227043\",\"formation_source\":\"LIVED_FORM_AFFECT\",\"location\":\"workshop\",\"not_conscious_reason_or_world_fact\":true,\"object_affect_ref\":null,\"path_digest\":\"d20359e2cd63288d71aad0c59275e4ea8e07acb37bf7c7c5fd32690768f3ae1a\",\"private_comparison_ref\":null,\"source_kind\":\"RECEIVED_SIGN\"},\"affect_name\":\"own outward sounding\",\"personal_sense\":\"The bodily act of making a sound outward remains a possible movement of activity, without any received answering effect.\",\"course_orientation\":\"APPROACH\"}]}},\"mother_after_child_signal_action\":{\"packet_sha256\":\"bdeae8ee886508cbf322bb262efe43ded7aab6f6145c0d975d2192311409c8e2\",\"proposal\":{\"task\":\"actor_attempt\",\"practical_option_id\":\"repeat_material_feeding_2fc2c9cfa8bb8314\"}},\"child_after_maternal_response_development\":{\"packet_sha256\":\"056baff6d0e2aad34b699d41ec84057e321e7687b5748ab25d96d4eb03c85d09\",\"proposal\":{\"task\":\"development\",\"candidates\":[{\"kind\":\"ACQUIRE_ACTIVITY_AFFECT\",\"basis\":{\"actor\":\"nadia\",\"clock\":13,\"cross_setting_care_reconstitution\":{\"new_care_source_digest\":\"aef4a7ca2ac00b864902f537ce29e014f1bb0c62ec20e7c27d68495fe528a4f9\",\"not_remote_recruitment_identity_recognition_or_new_care_right\":true,\"prior_care_source_digest\":\"70ce9dd15b9d5597dc02a9819ec82d65b564fd65c5dcfc26cbfc62898e0854b3\",\"prior_scope\":{\"giver_ref\":\"mother\",\"location\":\"home\"}},\"cue_terms\":[\"coactor_present\",\"mother\"],\"current_cue_ref\":\"cue_2aa800f3dc819fc9\",\"current_event_ref\":\"objective_ba3e04d983ea091b\",\"current_experience_ref\":\"experience_1732bad8f775f3bc\",\"episode_digest\":\"4cc8c2f8866557e93f53fcf67f09ba4f46a90c052e55a1052586d11c1d639e8e\",\"formation_source\":\"LIVED_FORM_AFFECT\",\"location\":\"workshop\",\"not_conscious_reason_or_world_fact\":true,\"object_affect_constitution\":{\"affect_constitution_digest\":\"b4b1644eef04786c2ccd9f4e02a3776576481d53f8d276ad09549895fd03fd8a\",\"depth\":1,\"form_ref\":\"lived_form_affect_c9b519fbc87d0b8c\",\"origin_event_ref\":\"objective_e8d1d156918311a6\"},\"object_affect_ref\":\"lived_form_affect_c9b519fbc87d0b8c\",\"path_digest\":\"67772be8fcff0dc270e5e1d225c08ae603f92244a71740dccba0ff1dab7d920f\",\"private_comparison_ref\":null,\"received_care_affect_scope\":{\"giver_ref\":\"mother\",\"location\":\"workshop\"},\"received_care_affect_source\":{\"care_event_digest\":\"c7fed7ac2fe16b9819294e555cd5e85e0e27ac4adfbcc21bdd9597d98c8de50f\",\"care_event_ref\":\"personally_experienced_care_653a6df39bc9005d\",\"giver_ref\":\"mother\",\"location\":\"workshop\",\"not_cause_love_consent_or_future_availability\":true,\"participation_digest\":\"9a20a2a1380e73417b4de707b8116da7861154c1dc759f5b13062499969edc27\",\"participation_ref\":\"participation_18ff2ba18ff916ca\",\"received_sign_ref\":\"cue_2aa800f3dc819fc9\",\"relief_axes\":[\"nutrition\"]},\"source_kind\":\"RECONSTITUTED_PARTICULAR_CARE\"},\"affect_name\":\"feeding relief encountered again elsewhere\",\"personal_sense\":\"This particular caregiver's received feeding in this other setting can acquire a renewed approach significance through the actual nutritional relief; the earlier contrary formation need not disappear.\",\"course_orientation\":\"APPROACH\"}]}}}")
    MODEL_DECISIONS.update(json.loads("{\"extended_route_maternal_cultural_development\":{\"packet_sha256\":\"7c6652067d2fa995ac34a70dde9d3c1a1ad96f79994fdc2e9e21a71d8c3f63fd\",\"proposal\":{\"task\":\"development\",\"candidates\":[{\"kind\":\"MEMORY\",\"received_event_memory_ref\":\"cue_12d55d791fd12f33\",\"content\":\"Hearing the neighbor sing in the workshop stays with me as a possibility of singing myself, alongside the ordinary work of looking after things.\",\"cue_terms\":[\"sing\"]}]}}}"))
    MODEL_DECISIONS.update(json.loads("{\"extended_route_reentry_mother_action\":{\"packet_sha256\":\"5b4c81d1e67eda64281811a8800eb6a8a95c200652348f71a6eee51b79682684\",\"proposal\":{\"task\":\"actor_attempt\",\"practical_option_id\":\"practical_option_2080f59ceaf54483\"}}}"))
    MODEL_DECISIONS.update(json.loads("{\"extended_route_reentry_child_action\":{\"packet_sha256\":\"ef0a0fed3382f8a9044adfcb23edd10acceb400d89301e445bb8a731098628b6\",\"proposal\":{\"task\":\"actor_attempt\",\"practical_option_id\":\"practical_option_b00eef81391613a7\"}}}"))
    class CaptureComplete(RuntimeError):pass
    def bridge(self,task,p,slot):
        digest=hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
        if getattr(self,'extended_controlled',False):
            # Separate explicit controlled arm; no claim of conversational inference.
            out=deepcopy(self.MODEL_DECISIONS[slot]['proposal'])
            if task=='actor_attempt':
                opts=p['practical_options']
                same=[q for q in opts if q['option_id']==out['practical_option_id']]
                if not same:
                    if slot=='maternal_cultural_action':
                        same=[q for q in opts if q.get('received_singing_memory_choice')]
                    elif slot=='mother_after_child_signal_action':
                        same=[q for q in opts if q['operation']=='FEED' and q['option_id'].startswith('repeat_material_feeding_')]
                    elif slot=='child_cultural_setting_action':
                        same=[q for q in opts if q['operation']=='SIGNAL' and q['option_id'].startswith('practical_option_')]
                self.assertEqual(len(same),1,(slot,same))
                out['practical_option_id']=same[0]['option_id']
            elif slot=='maternal_cultural_development':
                offers=p['historically_possible_received_event_memories']
                self.assertEqual(len(offers),1)
                out['candidates'][0]['received_event_memory_ref']=offers[0]['received_event_memory_ref']
            else:
                target=out['candidates'][0]['basis']
                offers=[q for q in p['historically_possible_lived_affects'] if q['source_kind']==target['source_kind'] and q.get('object_affect_ref')==target.get('object_affect_ref') and q.get('cue_terms')==target.get('cue_terms')]
                self.assertEqual(len(offers),1,(slot,offers))
                out['candidates'][0]['basis']=offers[0]
            print('MINE_R16_CONTROLLED_DECISION',json.dumps({'slot':slot,'digest':digest,'proposal':out},sort_keys=True),flush=True)
            return out
        if getattr(self,'extended_route',False):
            old=self.MODEL_DECISIONS.get(slot)
            slot='extended_route_'+slot
            row=self.MODEL_DECISIONS.get(slot)
            if row is None and old and old['packet_sha256']==digest:row=old
        else:row=self.MODEL_DECISIONS.get(slot)
        if row is None:
            print('MINE_ADULT_MODEL_CAPTURE',json.dumps({'slot':slot,'task':task,'digest':digest,'packet':p},sort_keys=True),flush=True)
            raise self.CaptureComplete(slot)
        if row['packet_sha256']!=digest or row['proposal'].get('task')!=task:raise ValueError('MODEL_ENCOUNTER_PACKET_MISMATCH')
        print('MINE_ADULT_MODEL_APPLIED',json.dumps({'slot':slot,'digest':digest,'proposal':row['proposal']},sort_keys=True),flush=True)
        return deepcopy(row['proposal'])

    def test_adult_received_meaning_optional_exercise_after_care_and_transport(self):
        from um_sorok_organism.ordinary_occasions import (DROP_IN_SERIES_POLICY,history,
            read_personally_received_cultural_contacts)
        from um_sorok_organism.reflective_regulation import received_event_memory_standing
        from um_sorok_organism.constitution import actor_access
        from um_sorok_organism.ordinary_occasions import _present_received_singing_history
        self.assertEqual(gitblob('tests/test_h429_cultural_meaning_recurrence.py'),'665df220a275c542cabd84b00a24958be0453578')
        outcomes=[]
        captures=[]
        for acquire,exercise,conversational,extended,controlled in ((False,False,False,False,False),(True,False,False,False,False),(True,True,False,False,False),(True,True,True,False,False),(True,True,True,True,True),(True,True,True,True,False)):
            self.extended_route=extended
            self.extended_controlled=controlled
            with self.subTest(acquire=acquire,exercise=exercise,conversational=conversational,extended=extended,controlled=controlled), TemporaryDirectory() as d:
                db=str(Path(d)/'life')
                ctl={'phase':'feed','mother_offers':[],'child_offers':[],'options':[]}
                def policy(task,p):
                    aid=p['actor']['id'] if 'actor' in p else None
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='actor_attempt':
                        if ctl['phase']=='reentry_mother_response' and aid=='mother':
                            print('MINE_R18_MOTHER_PACKET',json.dumps(p,sort_keys=True),flush=True)
                            if controlled:
                                opts=[q for q in p['practical_options'] if q['operation']=='FEED' and q['option_id'].startswith('repeat_material_feeding_')]
                                if opts:
                                    self.assertEqual(len(opts),1)
                                    return {'task':task,'practical_option_id':opts[0]['option_id']}
                                return {'task':task,'action':'WAIT'}
                            return self.bridge(task,p,'reentry_mother_action')
                        if ctl['phase']=='reentered_workshop' and aid=='nadia':
                            print('MINE_R17_REENTRY_PACKET',json.dumps(p,sort_keys=True),flush=True)
                            if controlled:
                                opts=[q for q in p['practical_options'] if q['operation']=='SIGNAL' and q['option_id'].startswith('practical_option_')]
                                self.assertEqual(len(opts),1,opts)
                                return {'task':task,'practical_option_id':opts[0]['option_id']}
                            return self.bridge(task,p,'reentry_child_action')
                        if conversational and ctl['phase']=='mother_after_child_signal' and aid=='mother':
                            out=self.bridge(task,p,'mother_after_child_signal_action')
                            selected=[q for q in p['practical_options'] if q['option_id']==out.get('practical_option_id')]
                            ctl['mother_after_signal_selected']=selected[0]['operation'] if selected else out.get('action')
                            return out
                        if conversational and ctl['phase']=='child_in_cultural_setting' and aid=='nadia':
                            out=self.bridge(task,p,'child_cultural_setting_action')
                            selected=[q for q in p['practical_options'] if q['option_id']==out.get('practical_option_id')]
                            ctl['child_selected']=selected[0]['operation'] if selected else out.get('action')
                            return out
                        if ctl['phase']=='later' and aid=='mother':
                            opts=[q for q in p.get('practical_options',[]) if q.get('received_singing_memory_choice')]
                            ctl['options']=deepcopy(opts)
                            if conversational:return self.bridge(task,p,'maternal_cultural_action')
                            if exercise and opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
                        return {'task':task,'action':'REFUSE' if p.get('requesting_actor') else 'WAIT'}
                    self.assertEqual(task,'development')
                    if conversational and ctl['phase']=='mother_after_child_signal' and aid=='nadia':
                        out=self.bridge(task,p,'child_after_maternal_response_development');ctl['child_after_maternal_response_development']=deepcopy(out);return out
                    if conversational and ctl['phase']=='child_in_cultural_setting' and aid=='nadia':
                        out=self.bridge(task,p,'child_cultural_setting_development');ctl['child_development']=deepcopy(out);return out
                    if ctl['phase'] in ('feed','care') and aid=='nadia':
                        bases=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']=='RECEIVED_PARTICULAR_CARE']
                        if bases:return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':bases[0],
                           'affect_name':'actual household care '+ctl['phase'],'personal_sense':'This encounter can bear its own significance.',
                           'course_orientation':'WITHHOLD' if ctl['phase']=='feed' else 'APPROACH'}]}
                    if ctl['phase']=='song' and aid in ('mother','nadia'):
                        offers=p.get('historically_possible_received_event_memories',[])
                        ctl['mother_offers' if aid=='mother' else 'child_offers'].extend(deepcopy(offers))
                        if aid=='mother' and conversational:return self.bridge(task,p,'maternal_cultural_development')
                        if aid=='mother' and acquire and offers:
                            return {'task':task,'candidates':[{'kind':'MEMORY','received_event_memory_ref':offers[0]['received_event_memory_ref'],
                                'content':'That song remains a distinct possibility of ordinary life.','cue_terms':['sing']}]}
                    return {'task':task,'candidates':[]}
                svc=ValidatingSemanticService(CallbackLLMProvider(policy))
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w,people=mobility_world()
                    if extended:
                        # Initial authored condition, not retroactive alteration of a used route.
                        edge,=[e for e in w['ordinary_route_network']['edges'] if e['id']=='home-workshop']
                        self.assertEqual(edge['last_clock'],12)
                        edge['last_clock']=100
                    c={'id':'free-song','policy':DROP_IN_SERIES_POLICY,'source_ref':'fictional two ordinary singing occasions','site':'workshop',
                       'activity':'SING','participants':[],'places':2,'start':5,'end':8,'series_interval':5,'series_occurrences':2,
                       'eligibility_policy':OPEN_ROSTER_POLICY,'public_notice_ref':'song-notice'}
                    w['ordinary_occasion_charters']={c['id']:c}
                    w['public_notices'].append({'id':'song-notice','location':'workshop','public':True,
                        'effective_from':0,'effective_until':5,'public_text':'Two separate opportunities to sing.',
                        'ordinary_occasion_terms':occasion_terms(c)})
                    r.ledger.initialize(w,people)
                    def world():return r.ledger.world()[1]
                    self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                    ctl['phase']='care'
                    self.assertEqual(r.step('mother',requested_action='CARE',target='nadia')['status'],'PERFORMED')
                    ctl['phase']='quiet'
                    self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                    self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                    self.assertEqual(r.step('mother',requested_action='INSPECT',object_ref='song-notice')['status'],'PERFORMED')
                    self.assertEqual(world()['clock'],5)
                    first,second=drop_in_ref('free-song',5),drop_in_ref('free-song',10)
                    ctl['phase']='song'
                    snapshot=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    try:result=r.step('neighbor',requested_action='SING',object_ref=first)
                    except self.CaptureComplete as e:
                        self.assertTrue(conversational)
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snapshot)
                        captures.append(str(e));continue
                    self.assertEqual(result['status'],'PERFORMED')
                    received={a:read_personally_received_cultural_contacts(r.ledger,a,5,6)['contacts'] for a in ('mother','nadia')}
                    self.assertTrue(all(len(v)==1 for v in received.values()))
                    self.assertTrue(ctl['mother_offers'])
                    child=r.ledger.actor('nadia')[1]
                    roots=[f for f in child['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE']
                    self.assertEqual(len(roots),2)
                    m=r.ledger.actor('mother')[1]
                    memories=[x for x in m.get('memories',[]) if x.get('received_event_memory',{}).get('sign_ref')==received['mother'][0]['received_sign_ref']]
                    self.assertEqual(len(memories),int(acquire))
                    for mem in memories:self.assertTrue(received_event_memory_standing(m,'mother',mem))
                    ctl['phase']='quiet'
                    adv=r.continue_mixed_history(10,ordinary_span=100,detail_beats=1,period_processes=[])
                    self.assertEqual(adv['status'],'MODELED_HISTORY_CUT_REACHED')
                    w=world();m=r.ledger.actor('mother')[1]
                    contexts=_present_received_singing_history(w,m,actor_access(m,w),w['ordinary_occasion_charters']['free-song'],second)
                    self.assertEqual(len(contexts),1)
                    pre=hashlib.sha256(json.dumps(w,sort_keys=True).encode()).hexdigest()
                    checkpoint=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    r.close();r=ConstitutiveRuntime(db,semantic=svc)
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),checkpoint)
                    ctl['phase']='later'
                    try:result=r.step('mother')
                    except self.CaptureComplete as e:
                        self.assertTrue(conversational)
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),checkpoint)
                        captures.append(str(e));continue
                    self.assertEqual((result['attempt'],result['status']),('SING' if exercise else 'WAIT','PERFORMED'))
                    self.assertEqual(bool(ctl['options']),acquire)
                    m=r.ledger.actor('mother')[1]
                    selected=[q['selected_received_singing_course_analytic_only'] for q in m['evidence_paths'] if q.get('selected_received_singing_course_analytic_only',{}).get('received_singing_memory_choice')]
                    self.assertEqual(bool(selected),exercise)
                    w=world();acts=history(w)[-1]
                    self.assertEqual(set(acts[first]),{'neighbor'})
                    self.assertEqual(set(acts.get(second,{})),{'mother'} if exercise else set())
                    child=r.ledger.actor('nadia')[1]
                    for f in roots:self.assertTrue(lived_affect_standing(materialize(child,w),f))
                    self.assertTrue(r.verify()['valid'])
                    child_received_mother=read_personally_received_cultural_contacts(r.ledger,'nadia',10,11)['contacts']
                    self.assertEqual([x['other_as_received'] for x in child_received_mother],['mother'] if exercise else [])
                    self.assertFalse(any(x.get('own_experience_ref')==q.get('experience_ref') for x in child_received_mother for q in child.get('lived_genesis_episodes',[])))
                    child_act=None;maternal_response=None
                    if conversational:
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        ctl['phase']='child_in_cultural_setting'
                        try:child_act=r.step('nadia')
                        except self.CaptureComplete as e:
                            self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                            captures.append(str(e));continue
                        self.assertEqual(child_act['attempt'],ctl['child_selected'])
                        self.assertIn(child_act['status'],('PERFORMED','PARTIAL','BLOCKED'))
                        own_after=r.ledger.actor('nadia')[1];own_world=world()
                        proposed=ctl['child_development']['candidates'][0]
                        child_new=[f for f in own_after['forms'].values() if f.get('lived_affect',{}).get('basis')==proposed['basis']]
                        self.assertEqual(len(child_new),1)
                        self.assertTrue(lived_affect_standing(materialize(own_after,own_world),child_new[0]))
                        ctl['child_own_form']=deepcopy(child_new[0])
                        self.assertTrue(r.verify()['valid'])
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        ctl['phase']='mother_after_child_signal'
                        try:response=r.step('mother')
                        except self.CaptureComplete as e:
                            self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                            captures.append(str(e));continue
                        self.assertEqual(response['attempt'],ctl['mother_after_signal_selected'])
                        child_post=r.ledger.actor('nadia')[1];w_post=world()
                        for form in roots+child_new:self.assertTrue(lived_affect_standing(materialize(child_post,w_post),form))
                        self.assertTrue(r.verify()['valid'])
                        self.assertEqual((response['attempt'],response['status']),('FEED','PERFORMED'))
                        self.assertGreater(child_post['body']['nutrition'],own_after['body']['nutrition'])
                        chosen=ctl['child_after_maternal_response_development']['candidates'][0]
                        formed=[v for k,v in child_post['forms'].items() if k not in own_after['forms'] and v.get('lived_affect',{}).get('basis')==chosen['basis']]
                        self.assertEqual(len(formed),1)
                        self.assertTrue(lived_affect_standing(materialize(child_post,w_post),formed[0]))
                        ctl['reconstituted_form']=deepcopy(formed[0])
                        maternal_response={'attempt':response['attempt'],'status':response['status'],'child_body_before':deepcopy(own_after['body']),'child_body_after':deepcopy(child_post['body']),'child_development':ctl.get('child_after_maternal_response_development'),'child_new_forms':[deepcopy(v) for k,v in child_post['forms'].items() if k not in own_after['forms']]}
                    # R15: native cross-setting affect standing, source-specific dependence,
                    # and later situated availability. No new organism owner or induced formation.
                    if conversational:
                        new=ctl['reconstituted_form']
                        parent_ref=new['lived_affect']['basis']['object_affect_ref']
                        source=new['lived_affect']['basis']['received_care_affect_source']['care_event_ref']
                        parent=child_post['forms'][parent_ref]
                        parent_source=parent['lived_affect']['basis']['received_care_affect_source']['care_event_ref']
                        self.assertNotEqual(source,parent_source)
                        def standing(a,f):return lived_affect_standing(materialize(a,world()),f)
                        def active_ids(a):return {q['id'] for q in compose(materialize(a,world()),actor_access(a,world())).recruited}
                        before_ids=active_ids(child_post)
                        root_ids={f['id'] for f in roots}
                        cuts={}
                        for name,cut_ref in (('new',source),('parent',parent_source)):
                            bad=deepcopy(child_post)
                            before=len(bad['experienced_care_events'])
                            bad['experienced_care_events']=[x for x in bad['experienced_care_events'] if x['id']!=cut_ref]
                            self.assertEqual(len(bad['experienced_care_events']),before-1)
                            cuts[name]={'new':standing(bad,new),'roots':{f['id']:standing(bad,f) for f in roots},
                                'own_expression':standing(bad,ctl['child_own_form'])}
                        self.assertFalse(cuts['new']['new'])
                        self.assertTrue(all(cuts['new']['roots'].values()))
                        self.assertFalse(cuts['parent']['new'])
                        self.assertFalse(cuts['parent']['roots'][parent_ref])
                        self.assertTrue(all(v for k,v in cuts['parent']['roots'].items() if k!=parent_ref))
                        self.assertTrue(all(c['own_expression'] for c in cuts.values()))
                        checkpoint=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        r.close();r=ConstitutiveRuntime(db,semantic=svc)
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),checkpoint)
                        self.assertTrue(standing(r.ledger.actor('nadia')[1],new))
                        self.assertEqual(active_ids(r.ledger.actor('nadia')[1]),before_ids)
                        print('MINE_R15_CROSS_SETTING_STANDING',json.dumps({'new':new['id'],'parent':parent_ref,'parent_orientation':parent['lived_affect']['course_orientation'],'new_orientation':new['lived_affect']['course_orientation'],
                            'workshop_active':sorted(before_ids & (root_ids|{new['id']})),
                            'cuts':cuts,'cold_reload':True},sort_keys=True),flush=True)
                    ctl['phase']='quiet'
                    self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                    child=r.ledger.actor('nadia')[1];w=world()
                    cchild=materialize(child,w)
                    active={q['id'] for q in compose(cchild,actor_access(child,w)).recruited}
                    self.assertTrue({f['id'] for f in roots}<=active)
                    if conversational:
                        new=ctl['reconstituted_form']
                        self.assertTrue(lived_affect_standing(cchild,new))
                        self.assertNotIn(new['id'],active)
                        home_active=sorted(active & ({f['id'] for f in roots}|{new['id']}))
                        from um_sorok_organism.ordinary_mobility import route_available
                        before_trip=world()
                        route_open=route_available(before_trip,'home','workshop','DEPENDENT')[0]
                        self.assertEqual(route_open,extended)
                        trip=r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')
                        again=r.ledger.actor('nadia')[1]
                        again_active=active_ids(again)
                        self.assertTrue(standing(again,new))
                        self.assertTrue(all(standing(again,f) for f in roots))
                        self.assertTrue(r.verify()['valid'])
                        print('MINE_R15_SITUATED_RETURN',json.dumps({'home_active':home_active,'return_attempt':trip['attempt'],
                            'return_status':trip['status'],'location':again['location'],
                            'route_open':route_open,'before_clock':before_trip['clock'],'extended':extended,
                            'return_active':sorted(again_active & ({f['id'] for f in roots}|{new['id']})),
                            'new_standing':True},sort_keys=True),flush=True)
                        if extended:
                            # If route is open but body or local permission still blocks the trip,
                            # preserve the actual adverse and recover bodily means through REST.
                            if trip['status']=='BLOCKED':
                                before_rest=r.ledger.actor('mother')[1]['body']['rest']
                                rest=r.step('mother',requested_action='REST')
                                after_rest=r.ledger.actor('mother')[1]['body']['rest']
                                self.assertEqual(rest['status'],'PERFORMED')
                                self.assertGreater(after_rest,before_rest)
                                trip=r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')
                                print('MINE_R16_RECOVERY',json.dumps({'before_rest':before_rest,'after_rest':after_rest,
                                    'retry':trip['status'],'location':r.ledger.actor('nadia')[1]['location']},sort_keys=True),flush=True)
                            self.assertEqual(trip['status'],'PERFORMED')
                            again=r.ledger.actor('nadia')[1]
                            current=active_ids(again)
                            self.assertIn(new['id'],current)
                            self.assertFalse(root_ids & current)
                            self.assertTrue(standing(again,new))
                            checkpoint=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                            r.close();r=ConstitutiveRuntime(db,semantic=svc)
                            self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),checkpoint)
                            self.assertEqual(active_ids(r.ledger.actor('nadia')[1]),current)
                            print('MINE_R16_RECRUITMENT',json.dumps({'active':sorted(current & (root_ids|{new['id']})),
                                'controlled':controlled,'all_earlier_stand':all(standing(r.ledger.actor('nadia')[1],f) for f in roots),
                                'new_stands':True,'cold_reload':True},sort_keys=True),flush=True)
                            ctl['phase']='reentered_workshop'
                            snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                            try:later=r.step('nadia')
                            except self.CaptureComplete as e:
                                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                                print('MINE_R17_CAPTURE_ONLY',str(e),flush=True)
                            else:
                                self.assertTrue(r.verify()['valid'])
                                later_child=r.ledger.actor('nadia')[1]
                                self.assertTrue(standing(later_child,new))
                                self.assertTrue(all(standing(later_child,f) for f in roots))
                                print('MINE_R17_REENTRY_ACTIVITY',json.dumps({'attempt':later['attempt'],'status':later['status'],'controlled':controlled,'body_before':again['body'],'body_after':later_child['body'],'new_standing':True},sort_keys=True),flush=True)
                                ctl['phase']='reentry_mother_response'
                                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                                maternal_before=r.ledger.actor('mother')[1]['body']
                                try:follow=r.step('mother')
                                except self.CaptureComplete as e:
                                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                                    print('MINE_R18_CAPTURE_ONLY',str(e),flush=True)
                                else:
                                    after_response=r.ledger.actor('nadia')[1]
                                    self.assertTrue(r.verify()['valid'])
                                    self.assertTrue(standing(after_response,new))
                                    self.assertTrue(all(standing(after_response,f) for f in roots))
                                    print('MINE_R18_INDEPENDENT_RESPONSE',json.dumps({'attempt':follow['attempt'],'status':follow['status'],'controlled':controlled,'body_before':later_child['body'],'body_after':after_response['body'],'new_standing':True,'mother_body_before':maternal_before,'mother_body_after':r.ledger.actor('mother')[1]['body'],'new_child_forms':sorted(set(after_response['forms'])-set(later_child['forms']))},sort_keys=True),flush=True)


                    self.assertTrue(r.verify()['valid'])
                    row={'acquire':acquire,'exercise':exercise,'conversational':conversational,'extended_route':extended,'controlled':controlled,'preworld':pre,'mother_received':received['mother'],
                         'child_received_mother_after_own_choice':child_received_mother,'child_prior_care_recruited_at_home':sorted(active & {f['id'] for f in roots}),
                         'child_own_cultural_setting_action':None if child_act is None else {'attempt':child_act['attempt'],'status':child_act['status'],'development_proposal':ctl.get('child_development'),'admitted_own_affect':ctl.get('child_own_form')},
                         'maternal_response_after_child_signal':maternal_response,
                         'nadia_received':received['nadia'],'mother_memory_offers':ctl['mother_offers'],
                         'child_memory_offers':ctl['child_offers'],'memory_ref':memories[0]['id'] if memories else None,
                         'actual_attempt':result['attempt'],'actual_status':result['status'],'selected':selected,
                         'child_earlier_care_roots_standing':[f['id'] for f in roots]}
                    outcomes.append(row)
                    print('MINE_HOUSEHOLD_ADULT_CULTURAL_RECURRENCE',json.dumps(row,sort_keys=True),flush=True)
                finally:r.close()
        self.assertEqual(len({x['preworld'] for x in outcomes if not x['extended_route']}),1)
        self.assertEqual([x['actual_attempt'] for x in outcomes[:3]],['WAIT','WAIT','SING'])
        self.assertEqual(len(outcomes)+len(captures),6)
        if captures:print('MINE_ADULT_MODEL_CAPTURE_ONLY',json.dumps(captures),flush=True)
        else:self.assertEqual(outcomes[-1]['actual_attempt'],'SING')

if __name__=='__main__':unittest.main(verbosity=2)
