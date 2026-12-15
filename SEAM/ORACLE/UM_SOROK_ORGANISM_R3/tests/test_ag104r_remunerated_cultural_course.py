"""Actual practice ancestry, accepted terms, separate paid and unpaid expressive acts."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h122_open_ordinary_life import habitat
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref
from um_sorok_organism.labor_dependency import CONTRIBUTION_POLICY,remunerated_contribution_basis

class RemuneratedCulturalCourse(unittest.TestCase):
    def arm(self,db,mode,articulation=None,portable=None,generativity=None,spoken=None,period_revision=None,period_continuation=None,care_receipt=False,care_checkpoint=None,prospective_affect=False,care_period=False):
        stage={'action':'WAIT','notice':False,'trial':False,'takeup':False,'routine':False,'choice':None,'affect_phase':None}
        offered=[];seen=[]
        coarse_paid=mode.startswith('coarse_paid')
        wagecare=mode.startswith('wagecare_')
        reverse=mode.startswith('wagecare_reverse')
        crossaffect=mode.startswith('wagecare_affect')
        carewithhold=mode=='wagecare_carewithhold'
        arrears=mode in ('arrears_household','arrears_household_decline')
        coarse_standing=mode in ('coarse_paid_standing_full','coarse_paid_standing_partial')
        standing=mode in ('standing_full','standing_partial','standing_repaid') or coarse_standing
        feeding=bool(generativity and generativity.startswith('feed_'))
        spoken_words='A voice is not exhausted by the wage paid for its exercise.'
        second_words='What we freely give can still cost us more than we can spare.'
        recursive_speech=spoken in ('recursive_local','recursive_remote','recursive_unexercised')
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.',**({'speech':second_words if stage.get('speech_second') else spoken_words} if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE' else {})}
            if task=='prospective_course_election':
                if stage.get('care_period_election'):
                    rows=[q for q in p['options'] if q['option']['operation']=='CARE']
                    self.assertEqual(len(rows),int(not carewithhold))
                    if rows:
                        q,=rows;c=q['course_constitution']
                        self.assertEqual(q['particular_care_recipient_ref'],'nadia')
                        self.assertEqual(c['particular_care_course_context'],{'recipient_ref':'nadia','operation':'CARE'})
                        self.assertEqual({x['polarity'] for x in c.get('course_historical_currents',[])},{'APPROACH'} if mode=='wagecare_both' else set())
                    return {'task':task,'selected_option_ids':[q['option']['option_id'] for q in rows]}
                if stage.get('prospective_affect_election'):
                    self.assertEqual(p['accessible']['actor'],'a')
                    self.assertEqual(p['situated']['actor'],'a')
                    self.assertTrue(p['analytic_recruitment_not_actor_transparent_self_knowledge'])
                    rows=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='SING']
                    bykind={q['course_constitution']['singing_course_context']['kind']:q for q in rows}
                    self.assertEqual(set(bykind),{'UNPAID_SINGING','REMUNERATED_SINGING'})
                    for k,row in bykind.items():
                        c=row['course_constitution']
                        self.assertEqual([p['project_id'] for p in c['project_courses']],[row['option']['project_ref']])
                        self.assertTrue(c['not_conscious_self_account_or_future_exercise'])
                        vals=[f for f in c.get('course_affective_organizations',[]) if f['basis'].get('singing_course_context')]
                        self.assertTrue(all(f['basis']['singing_course_context']['kind']==k for f in vals))
                        expected=[] if mode=='affect_decline' else ['APPROACH' if k=='UNPAID_SINGING' or mode=='affect_shortfall_approach' else 'WITHHOLD']
                        self.assertEqual([f['course_orientation'] for f in vals],expected)
                    stage['prospective_affect_packet']=deepcopy(p)
                    chosen=[] if mode=='affect_decline' else [bykind['REMUNERATED_SINGING' if mode=='affect_shortfall_approach' else 'UNPAID_SINGING']['option']['option_id']]
                    return {'task':task,'selected_option_ids':chosen}
                if stage.get('successor_window'):
                    opts=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='SING']
                    paid,=[q for q in opts if q['option'].get('remunerated_period_basis')]
                    ordinary,=[q for q in opts if not q['option'].get('remunerated_period_basis')]
                    self.assertFalse(paid.get('own_received_course_history'))
                    self.assertFalse(ordinary.get('own_received_related_remunerated_history'))
                    if period_continuation=='unseen':
                        self.assertFalse(paid.get('own_received_related_remunerated_history'))
                    else:
                        related,=paid['own_received_related_remunerated_history']
                        source=related['received_predecessor_course']['course']
                        self.assertEqual(source['source_ref'],stage['predecessor_ref'])
                        self.assertEqual(source['own_material_delivery']['wage_arrears'],.15)
                        self.assertEqual(related['current_window_ref'],paid['option']['source_ref'])
                        self.assertNotEqual(source['source_ref'],related['current_window_ref'])
                    return {'task':task,'selected_option_ids':[(paid if period_continuation=='continue_paid' else ordinary)['option']['option_id']]}
                if stage.get('coarse_after_receipt'):
                    opts=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='SING']
                    paid,=[q for q in opts if q['option'].get('remunerated_period_basis')]
                    ordinary,=[q for q in opts if not q['option'].get('remunerated_period_basis')]
                    received,=paid['own_received_course_history']
                    self.assertEqual(received['course']['own_material_delivery']['wage_arrears'],.15)
                    # Same actual statement also reported the earlier training.
                    # Preserve it without making the paid shortfall an unpaid-course fact.
                    training,=ordinary['own_received_course_history']
                    self.assertEqual(training['course']['source_ref'],ordinary['option']['source_ref'])
                    self.assertEqual(training['course']['supported_practice_hours'],2.)
                    self.assertNotIn('own_material_delivery',training['course'])
                    self.assertNotEqual(training['course']['period_ref'],received['course']['period_ref'])
                    self.assertEqual(training['statement_event_ref'],received['statement_event_ref'])
                    ids=[ordinary['option']['option_id']]
                    if care_receipt:
                        care,=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                        received_care,=care['own_received_course_history']
                        self.assertEqual(received_care['course']['own_care_recipient_ref'],'nadia')
                        self.assertEqual(received_care['statement_event_ref'],received['statement_event_ref'])
                        ids.append(care['option']['option_id'])
                    return {'task':task,'selected_option_ids':ids}
                rows=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['actor']=='a' and q['option']['operation']=='SING']
                rows=[q for q in rows if bool(q.get('remunerated_period_basis'))==bool(stage.get('coarse_election'))]
                self.assertEqual(len(rows),1)
                ids=[rows[0]['option_id']] if mode!='no_training' and not (mode=='coarse_paid_abstain' and stage.get('coarse_election')) else []
                if care_receipt and stage.get('coarse_election'):
                    care,=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                    ids.append(care['option_id'])
                return {'task':task,'selected_option_ids':ids}
            if task=='actor_attempt':
                if stage.get('period_review') and p['actor']['id']=='a':
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK']
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage.get('household_op'):
                    from um_sorok_organism.earned_household_cash import GROUND
                    opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND and q['operation']==stage['household_op']]
                    if stage.get('household_amount') is not None:opts=[q for q in opts if q['earned_cash_basis'].get('amount')==stage['household_amount']]
                    return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                if p['actor']['id']=='b' and stage.get('speech'):
                    opts=[q for q in p['practical_options'] if q.get('project_id')=='speak-about-work' and q['operation']=='SPEAK']
                    self.assertEqual(len(opts),1)
                    return {'task':task,'practical_option_id':opts[0]['option_id'],'speech_intent':'Express a view of singing and wages.'}
                if p['actor']['id']!='a':return {'task':task,'action':'WAIT'}
                if stage.get('care_training'):
                    q,=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='particular-feeding'
                        and q['world_request']['addressed_party_ref']=='nadia' and q.get('selected_feeding_source')=='GIVER_HELD_FOOD']
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage.get('raw_care_probe'):
                    return {'task':task,'action':'CARE','project_id':'particular-care'}
                if stage.get('other_care_probe'):
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='other-care' and q['operation']=='CARE']
                    self.assertEqual(len(rows),1);self.assertEqual(rows[0]['world_request']['addressed_party_ref'],'c')
                    self.assertFalse(any(q.get('project_id')=='particular-care' and q['operation']=='CARE' for q in p['practical_options']))
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if stage.get('wagecare') or stage.get('care_period_training'):
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='particular-care' and q['operation']=='CARE' and q['world_request']['addressed_party_ref']=='nadia']
                    self.assertEqual(len(rows),1);return {'task':task,'practical_option_id':rows[0]['option_id']}
                if stage.get('feed_generation'):
                    opts=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_PERFORMED_MATERIAL_FEEDING' and q['world_request']['addressed_party_ref']=='nadia']
                    self.assertEqual(len(opts),1);return {'task':task,'practical_option_id':opts[0]['option_id']}
                if stage.get('generation_later'):
                    opts=[q for q in p['practical_options'] if q.get('project_id')==('feed-after-song' if feeding else 'rest-after-song') and q['operation']==('FEED' if feeding else 'REST')]
                    return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                if stage.get('inspect_articulation'):
                    opts=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q.get('world_request',{}).get('material_object_ref')==stage['inspect_articulation']]
                    self.assertEqual(len(opts),1)
                    return {'task':task,'practical_option_id':opts[0]['option_id']}
                if stage.get('reserve'):
                    opts=[q for q in p['practical_options'] if q['operation']=='RESERVE_EARNED_CASH']
                    self.assertEqual(len(opts),1)
                    return {'task':task,'practical_option_id':opts[0]['option_id']}
                if stage['trial']:
                    rows=[q for q in p.get('possible_end_trials',[]) if q.get('ordinary_course_basis_ref')]
                    return {'task':task,'possible_end_trial_id':rows[0]['trial_id']} if rows else {'task':task,'action':'WAIT'}
                if stage['choice']:
                    options=[q for q in p.get('practical_options',[]) if q.get('project_id') and q['operation']=='SING'
                             and q.get('world_request',{}).get('addressed_party_ref') is None
                             and q.get('world_request',{}).get('material_object_ref') is None]
                    offered[:]=deepcopy(options)
                    self.assertFalse(any(q.get('singing_course_context') for q in p.get('ensemble_options',[])))
                    if stage['choice']=='counterpart_probe':
                        ordinary=[q for q in options if q['grounds_status']=='AVAILABLE_SINGLE_PROJECT_COURSE'
                            and not any(a['course_orientation']=='WITHHOLD' for a in q.get('course_affective_organizations',[]))]
                        paid=[q for q in options if q['grounds_status']=='ACTOR_LOCAL_REMUNERATED_CONTRIBUTION']
                        return {'task':task,'practical_option_id':(ordinary or paid)[0]['option_id']}
                    if stage['choice']=='probe':
                        paid=[q for q in options if q['grounds_status']=='ACTOR_LOCAL_REMUNERATED_CONTRIBUTION'
                              and not any(a['course_orientation']=='WITHHOLD' for a in q.get('course_affective_organizations',[]))]
                        ordinary=[q for q in options if q['grounds_status']=='AVAILABLE_SINGLE_PROJECT_COURSE']
                        return {'task':task,'practical_option_id':(paid or ordinary)[0]['option_id']}
                    rows=[q for q in options if q['grounds_status']==('ACTOR_LOCAL_REMUNERATED_CONTRIBUTION' if stage['choice']=='paid' else 'AVAILABLE_SINGLE_PROJECT_COURSE')]
                    return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
                return {'task':task,'action':stage['action']}
            if task=='development':
                seen.append((p['actor']['id'],deepcopy(p['experience']['perceived_cues'])))
                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if stage.get('care_period_training'):
                    rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='CARE']
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':rows[0]['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}]} if rows else {'task':task,'candidates':[]}
                if stage.get('care_training'):
                    rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='FEED']
                    if rows:return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':rows[0]['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                    return {'task':task,'candidates':[]}
                if stage.get('period_review'):
                    offers=p.get('historically_possible_routine_revisions',[])
                    pair,=[q for q in offers if q['basis'].get('own_course_statement_basis',{}).get('related_received_remunerated_course')
                        and q['basis']['own_course_statement_basis']['course']['operation']==('FEED' if care_receipt else 'SING')]
                    self.assertTrue(any(q['basis']['routine_ref']==pair['basis']['routine_ref']
                        and 'related_received_remunerated_course' not in q['basis'].get('own_course_statement_basis',{}) for q in offers))
                    b=deepcopy(pair['basis']);related=b['own_course_statement_basis']['related_received_remunerated_course']
                    self.assertEqual(related['course']['own_material_delivery']['wage_arrears'],.15)
                    if period_revision=='abstain':return {'task':task,'candidates':[]}
                    if care_receipt:
                        own=b['own_course_statement_basis']['course']
                        self.assertEqual(own['own_care_recipient_ref'],'nadia')
                        self.assertEqual(own['own_material_delivery'],{'requested_food_units':2.,'consumed_food_units':2.})
                        self.assertEqual(own['period_ref'],related['course']['period_ref'])
                    if period_revision=='forge':
                        if care_receipt:b['own_course_statement_basis']['course']['own_care_recipient_ref']='b'
                        else:related['course']['own_material_delivery']['wage_arrears']=.5
                    return {'task':task,'candidates':[{'kind':'REVISE_RECURRENT_ROUTINE','basis':b,'mode':'RESIZE',
                        'dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.,**({'food_units_per_active_day':.5} if care_receipt else {})},
                        'interpretive_hypothesis':('I will try a smaller regular provision for this particular child with what I have left.' if care_receipt else
                            'I want to preserve some free singing, but not exhaust myself while earning.')}]}
                if stage.get('wagecare') or stage.get('reverse_formation'):
                    if reverse and not stage.get('reverse_formation'):return {'task':task,'candidates':[]}
                    rows=p.get('historically_possible_work_care_concerns',[]);stage['wagecare_offers']=deepcopy(rows)
                    if mode in ('wagecare_decline','wagecare_unpaid','wagecare_reverse_decline'):return {'task':task,'candidates':[]}
                    q,=rows;self.assertEqual(q['remunerated_singing_course']['kind'],'REMUNERATED_SINGING')
                    tendencies=[{'action':'SING','polarity':'WITHHOLD'},{'action':'CARE','polarity':'APPROACH'}]
                    if mode=='wagecare_both':tendencies.append({'action':'SING','polarity':'APPROACH'})
                    if carewithhold:tendencies=[{'action':'SING','polarity':'APPROACH'},{'action':'CARE','polarity':'WITHHOLD'}]
                    if reverse:self.assertEqual(q['sequence'],'CARE_THEN_REMUNERATED_SINGING')
                    signrefs=[q['current_work_sign_ref'],q['current_recipient_presence_ref']] if reverse else [q['care_sign_ref'],q['recipient_presence_ref']]
                    prior=q['prior_care_episode_ref'] if reverse else q['work_episode_ref']
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','work_care_basis_ref':q['id'],'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':signrefs,'prior_episode_refs':[prior],'source_form_refs':[]},'form':{'id':'wage-care','kind':'TENSION','content':'These actual paid vocal and particular care activities coexist in contradiction.','cues':['nadia'],'enables':['SING','CARE'],'scope':{'locations':['home'],'counterpart':'nadia'},'tendencies':tendencies},'activity_refs':q['project_refs']} ]}
                if stage.get('speech'):
                    rows=p.get('historically_possible_course_affect_revisions',[])
                    stage['speech_offers']=deepcopy(rows)
                    if stage.get('speech_second'):
                        derived=[q for q in rows if q.get('related_exercised_affect_use')]
                        if spoken=='recursive_unexercised':self.assertEqual(derived,[]);return {'task':task,'candidates':[]}
                        q,=[q for q in derived if q['target_singing_course_context']['kind']=='UNPAID_SINGING']
                        self.assertEqual(q['personally_received_course_articulation'],second_words)
                        self.assertEqual(bool(q.get('cross_setting_symbolic_reconstitution')),spoken=='recursive_remote')
                        return {'task':task,'candidates':[{'kind':'REVISE_ACTIVITY_AFFECT','basis':q,'affect_name':'cost of freely given song','personal_sense':'Giving expression freely is no guarantee of freedom from exhaustion.','course_orientation':'WITHHOLD'}]}
                    if spoken in ('accept','forge') or recursive_speech:
                        q,=[q for q in rows if q['target_singing_course_context']['kind']=='REMUNERATED_SINGING']
                        self.assertEqual(q['personally_received_course_articulation'],spoken_words)
                        self.assertEqual(q['received_lexical_source_actor'],'b')
                        q=deepcopy(q)
                        if spoken=='forge':q['personally_received_course_articulation']='Something never said.'
                        return {'task':task,'candidates':[{'kind':'REVISE_ACTIVITY_AFFECT','basis':q,'affect_name':'renewed significance','personal_sense':'The other person gives me a different way to understand this exercise.','course_orientation':'APPROACH'}]}
                    return {'task':task,'candidates':[]}
                if stage.get('generation'):
                    rows=[q for q in p.get('historically_exercised_affect_sources',[]) if q.get('cross_setting_exercised_symbolic_affect')]
                    if feeding:
                        stage['generation_offers']=deepcopy(rows)
                        if generativity in ('feed_accept','feed_wrong_target'):
                            q,=rows;ex=p['experience'];sign,=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_feed' and c.get('source_actor')=='a']
                            other='b' if generativity=='feed_wrong_target' else 'nadia'
                            present,=[c for c in ex['perceived_cues'] if c.get('kind')=='coactor_present' and c.get('source_actor')==other]
                            return {'task':task,'candidates':[{'kind':'ADD_FORM','formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id'],present['id']],
                                'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_affect_source_ref':q['id']},
                                'form':{'id':'care-after-song','kind':'MEDIATOR','content':'Room for my own expression can coexist with tending this particular child.','cues':['feed'],'enables':['FEED'],'scope':{'locations':['workshop'],'counterpart':other}},
                                'new_undertaking':{'id':'feed-after-song','object':'Particular shared nourishment','motive':'Keep a place for this child in the day.','means':['FEED'],'addressed_party_ref':other,'priority':.8}}]}
                        return {'task':task,'candidates':[]}
                    stage['generation_offers']=deepcopy(rows)
                    if generativity in ('accept','forge'):
                        q,=rows;ex=p['experience'];sign,=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_rest' and c.get('source_actor')=='a']
                        return {'task':task,'candidates':[{'kind':'ADD_FORM','formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],
                            'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_affect_source_ref':q['id'] if generativity!='forge' else 'invented'},
                            'form':{'id':'room-after-song','kind':'MEDIATOR','content':'The meaning of my singing need not exhaust my day. I can make room to recover.','cues':['rest'],'enables':['REST'],'scope':{'locations':['workshop']}},
                            'new_undertaking':{'id':'rest-after-song','object':'a separate restorative interval','motive':'Make room for my other bodily needs.','means':['REST'],'priority':.8}}]}
                    return {'task':task,'candidates':[]}
                if stage.get('inspect_articulation'):
                    rows=p.get('historically_possible_course_affect_revisions',[])
                    stage['articulation_offers']=deepcopy(rows)
                    if stage['inspect_articulation']=='later-articulation':
                        if portable=='accept':
                            q,=[q for q in rows if q.get('cross_setting_symbolic_reconstitution')]
                            self.assertEqual(q['target_singing_course_context']['kind'],'UNPAID_SINGING')
                            self.assertEqual(q['personally_received_course_articulation'],'What we give without payment can also cost us something.')
                            return {'task':task,'candidates':[{'kind':'REVISE_ACTIVITY_AFFECT','basis':q,'affect_name':'ambivalent generosity',
                                'personal_sense':'Unpaid activity too can claim more of me than I can give.','course_orientation':'WITHHOLD'}]}
                        return {'task':task,'candidates':[]}
                    if articulation in ('accept','forged'):
                        q,=[q for q in rows if q['target_singing_course_context']['kind']=='REMUNERATED_SINGING']
                        self.assertEqual(q['personally_received_course_articulation'],'A song may support our living without belonging wholly to its buyer.')
                        q=deepcopy(q)
                        if articulation=='forged':q['personally_received_course_articulation']='A different statement.'
                        return {'task':task,'candidates':[{'kind':'REVISE_ACTIVITY_AFFECT','basis':q,'affect_name':'renewed significance',
                            'personal_sense':'I can still exercise what matters to me while earning.','course_orientation':'APPROACH'}]}
                    return {'task':task,'candidates':[]}
                if stage['affect_phase']=='configure':
                    self.assertEqual(p['experience']['own_action'],'SING')
                    return {'task':task,'candidates':[{'kind':'REORGANIZE_PROJECT','project_id':p['experience']['own_practical_selection']['project_id'],'expected_difference':{'feature':'Own encountered vocal expression','direction':'UNKNOWN','sign_tags':['sing']}}]}
                if stage['affect_phase']=='appraise':
                    rows=p.get('historically_possible_delayed_appraisals',[])
                    self.assertTrue(rows)
                    q=rows[0]
                    return {'task':task,'candidates':[{'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':q['expectation_ref'],'perceived_cue_ref':q['source_perceived_cue_ref'],'appraisal':'ACTOR_INTERPRETS_SUPPORTED'}]}
                if stage['affect_phase']=='form':
                    rows=[q for q in p.get('historically_possible_activity_affects',[]) if q.get('singing_course_context') and q['object_affect_ref'] is None]
                    self.assertTrue(rows,'no differentiated actual course affect')
                    if mode=='affect_decline':return {'task':task,'candidates':[]}
                    q=rows[0];paid=q['singing_course_context']['kind']=='REMUNERATED_SINGING'
                    if paid:
                        receipts=q['personally_received_payment_course']
                        expected=[.1,0.,0.] if mode.startswith('affect_shortfall') else [.25,.25,.25]
                        self.assertEqual([receipts[k]['paid'] for k in ('origin','appraisal','current')],expected)
                    approach=not paid or mode in ('affect_shortfall_approach','wagecare_affect')
                    sense=('Even when poorly paid, this activity still matters to me.' if paid and approach
                        else 'I feel the cost of the contracted exercise.' if paid else 'This own exercise can be enjoyable')
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'delight' if approach else 'weariness','personal_sense':sense,'course_orientation':'APPROACH' if approach else 'WITHHOLD'}]}
                if stage['notice']:
                    rows=p.get('historically_possible_ordinary_course_ends',[])
                    if rows:
                        q=rows[0];return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','possible_object':'Explore singing again','possible_means':['SING'],'cue_terms':['sing'],'perceived_cue_ref':q['perceived_cue_ref'],'ordinary_course_end_basis':q}]}
                if stage['takeup']:return {'task':task,'candidates':p.get('historically_possible_ordinary_course_takeups',[])[:1]}
                if stage['routine']:
                    rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='SING']
                    if rows:return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':rows[0]['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w=habitat();w['sites']['home']['controller']='music_venue';w['institutions']['music_venue']={'controls':'home','wage':.25,'claims_output':True};w['accounts']['music_venue']=.1 if arrears or mode in ('shortfall','affect_shortfall','affect_shortfall_approach') else 2.
            if coarse_paid and mode in ('coarse_paid_shortfall','coarse_paid_elected_shortfall'):w['accounts']['music_venue']=.35
            if mode=='coarse_paid_elected_shortfall':
                from um_sorok_organism.prospective_course_statement import notice_ref
                nref=notice_ref('home');w['sites']['home']['prospective_course_statement_notice_ref']=nref
                w['public_notices'].append({'id':nref,'location':'home','origin_rule_ref':'home','public':True,
                    'effective_from':0,'effective_until':1000,'public_text':'Own aggregate course statement available for inspection.',
                    'public_terms':['own_course_inquiry']})
            if articulation:
                words=['cultural_course_articulation','singing','livelihood','articulation:A song may support our living without belonging wholly to its buyer.']
                if articulation=='irrelevant':words=['singing','schedule']
                w['public_notices'].append({'id':'cultural-articulation','location':'home','public':True,
                    'effective_from':0,'effective_until':1000,'public_text':'A song may support our living without belonging wholly to its buyer.' if articulation!='irrelevant' else 'Singing schedule.',
                    'public_terms':words})
            if portable:
                words=['cultural_course_articulation','singing','livelihood','articulation:What we give without payment can also cost us something.']
                w['public_notices'].append({'id':'later-articulation','location':'workshop','public':True,
                    'effective_from':0,'effective_until':1000,'public_text':words[-1][len('articulation:'):],'public_terms':words})
            people=[adult(a,a.upper()) for a in ('a','b','c')]
            if care_receipt:
                n=newborn('nadia','Nadia','home');n['body']['nutrition']=.35;people.append(n)
                people[0]['projects']=[{'id':'particular-feeding','object':'Particular nourishment','means':['CARE','FEED'],'addressed_party_ref':'nadia','status':'active'}]
                w.setdefault('holdings',{})['a']={'food':6.}
            if wagecare:
                n=newborn('nadia','Nadia','home');n['body']['comfort']=.1;people.append(n)
                people[0]['projects']=[{'id':'particular-care','object':'Care for Nadia','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]
                if carewithhold:people[0]['projects'].append({'id':'other-care','object':'Care for C','means':['CARE'],'addressed_party_ref':'c','status':'active'})
            if spoken:people[1]['projects']=[{'id':'speak-about-work','object':'Share a perspective on expressive work','means':['SPEAK'],'status':'active'}]
            if feeding:
                people.append(newborn('nadia','Nadia','workshop'))
                people[1]['location']='workshop'
                w['sites']['workshop'].update(food=3,shared_household_food=True,provisioning_rule='PROPORTIONAL_DECLARED_CLAIMS_R1')
            if standing:
                from um_sorok_organism.household_reproduction import POLICY as HOUSEHOLD_POLICY
                w['accounts'].update({'a':0.,'b':.15,'household-purse':0.,'music_venue':.5 if mode in ('standing_full','coarse_paid_standing_full') else .35})
                w['sites']['home'].update(food=1,food_price=.15)
                w['sites']['workshop']['shared_household_food']=True
                w['household_reproduction_charters']={'household':{'id':'household','policy':HOUSEHOLD_POLICY,'source_ref':'standing-trained-singing',
                    'site':'workshop','purse':'household-purse','members':['a','b'],'contributors':['a','b'],
                    'shoppers':['b'],'markets':['home'],'cash_unit':.25,'standing_interval':2,'standing_count':2,
                    'earned_standing_worksite':'home'}}
            if arrears:
                from um_sorok_organism.household_reproduction import POLICY as HOUSEHOLD_POLICY
                from um_sorok_organism.earned_payment_review import POLICY as REVIEW_POLICY
                w['accounts'].update({'a':0.,'b':.15,'household-purse':0.})
                w['sites']['home'].update(food=1,food_price=.15,earned_payment_review_policy=REVIEW_POLICY)
                w['sites']['workshop'].update(food=1,food_price=.25)
                people.append(newborn('nadia','Nadia'))
                w['household_reproduction_charters']={'household':{'id':'household','policy':HOUSEHOLD_POLICY,'source_ref':'trained-singing-household',
                    'site':'home','purse':'household-purse','members':['a','b','nadia'],'contributors':['a','b'],
                    'shoppers':['b'],'markets':['workshop'],'cash_unit':.25,'standing_interval':3,'standing_count':4,
                    'earned_cash_request_units':[.1,.15,.25]}}
            initial_cash=sum(w['accounts'].values())
            r.ledger.initialize(w,people)
            r.background(4);self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening'))['status'],'PERFORMED')
            stage.update(action='SING',notice=True);r.step('a');stage['notice']=False
            stage['trial']=True;self.assertEqual(r.step('a')['attempt'],'SING');stage['trial']=False
            stage['takeup']=True;r.step('a');stage['takeup']=False
            a=r.ledger.actor('a')[1];self.assertEqual(len(a['projects']),3 if carewithhold else 2 if wagecare or care_receipt else 1);pid=next(q['id'] for q in a['projects'] if q.get('means')==['SING'])
            stage.update(choice='ordinary',routine=True)
            for _ in range(3):self.assertEqual(r.step('a')['status'],'PERFORMED')
            stage.update(choice=None,routine=False,action='WAIT')
            r.step('a',requested_action='REST');r.background(2,[],electing_actor_ids=['a'])
            r.step('a',requested_action='REST')
            if crossaffect or mode in ('affect','affect_decline','affect_shortfall','affect_shortfall_approach'):
                stage.update(choice='ordinary',affect_phase='configure');r.step('a')
                for phase in (None,'appraise','form'):
                    stage['affect_phase']=None;r.step('a',requested_action='REST');stage['affect_phase']=phase
                    self.assertEqual(r.step('a')['status'],'PERFORMED')
                stage.update(choice=None,affect_phase=None);r.step('a',requested_action='REST')
            if care_period:
                stage['care_period_training']=True
                for _ in range(3):
                    self.assertEqual(r.step('a')['status'],'PERFORMED')
                stage['care_period_training']=False;r.step('a',requested_action='REST')
                a=r.ledger.actor('a')[1];routine,=[q for p in a['projects'] for q in p.get('recurrent_routines',[]) if q['operation']=='CARE']
                care_ref=routine['id']
            r.register_sourcefree_work_regime({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','site':'home','controller':'music_venue','eligible_workers':['a'],'delegates':['b'],'source_ref':'fictional paid cultural contribution','remunerated_operation':'SING','contribution_policy':CONTRIBUTION_POLICY,**({'arrears_repayment_policy':'SOURCEFREE_PROPORTIONAL_ARREARS_FROM_ACTUAL_SALE_R1'} if arrears or mode in ('standing_repaid','coarse_paid_shortfall','coarse_paid_elected_shortfall') else {})})
            notice=r.ledger.world()[1]['work_regimes']['home']['terms_notice_ref']
            self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=notice)['status'],'PERFORMED')
            if mode!='decline':
                stage['action']='ACCEPT_WORK_TERMS';self.assertEqual(r.step('a')['status'],'PERFORMED');stage['action']='WAIT'
            w=r.ledger.world()[1];a=r.ledger.actor('a')[1]
            qualified=mode not in ('decline','no_training');basis=remunerated_contribution_basis(w,a,pid)
            self.assertEqual(bool(basis),qualified, (a['projects'],a.get('practice_exposures'),w['work_regimes']))
            if qualified:
                for cut in ('contract','acceptance','notice','practice','allocation','takeup'):
                    ww,aa=deepcopy(w),deepcopy(a)
                    if cut=='contract':ww['work_regimes']['home']['contracts']={}
                    elif cut=='acceptance':ww['public_history']=[q for q in ww['public_history'] if q.get('action')!='ACCEPT_WORK_TERMS']
                    elif cut=='notice':ww['public_notices']=[q for q in ww['public_notices'] if q['id']!=notice]
                    elif cut=='practice':aa['practice_exposures']=[]
                    elif cut=='allocation':ww['historical_time_allocations']=[]
                    else:next(q for q in aa['projects'] if q['id']==pid)['takeup_evidence'].pop('ordinary_course_takeup_basis')
                    self.assertIsNone(remunerated_contribution_basis(ww,aa,pid),cut)
            if reverse:
                stage.update(choice=None,wagecare=True);self.assertEqual(r.step('a')['status'],'PERFORMED');stage.update(wagecare=False,reverse_formation=True)
                w=r.ledger.world()[1]
            stage['choice']='ordinary' if mode in ('unpaid','wagecare_unpaid') else 'paid'
            if qualified and mode not in ('unpaid','wagecare_unpaid'):
                with self.assertRaisesRegex(ValueError,'REMUNERATED_CONTRIBUTION'):r.plan('a',target='b')
            seen.clear();result=r.step('a');w2=r.ledger.world()[1];stage['reverse_formation']=False
            paid=qualified and mode not in ('unpaid','wagecare_unpaid');self.assertEqual(result['attempt'],'SING' if qualified else 'WAIT')
            self.assertEqual(result['status'],'PERFORMED');self.assertEqual(w2['sites']['home']['stock'],w['sites']['home']['stock'])
            self.assertEqual(len(w2['material_claims'])-len(w['material_claims']),int(paid))
            if paid:
                own=[c for aid,cs in seen if aid=='a' for c in cs if c['kind']=='own_contribution_payment']
                self.assertEqual(len(own),1);self.assertFalse(any(c['kind']=='own_contribution_payment' for aid,cs in seen if aid!='a' for c in cs))
                self.assertEqual(w2['public_history'][-1]['outcome'],'SING_PERFORMED')
                row=w2['material_claims'][-1];self.assertEqual(row['contribution_operation'],'SING');self.assertNotIn('goods_produced',row)
                amount=.1 if arrears or mode in ('shortfall','affect_shortfall','affect_shortfall_approach') else .25
                self.assertEqual((row['wage'],row['wage_due'],row['wage_unpaid']),(amount,.25,round(.25-amount,5)))
                self.assertAlmostEqual(w2['accounts']['music_venue'],w['accounts']['music_venue']-amount)
                self.assertAlmostEqual(w2['accounts']['a'],w['accounts']['a']+amount)
            else:self.assertEqual(w2['accounts'],w['accounts'])
            if paid:
                from um_sorok_organism.labor_dependency import historical_remunerated_contribution
                from um_sorok_organism.runtime import actor_received_sign_surface
                from um_sorok_organism.earned_household_cash import alternatives,RESERVE,history
                from um_sorok_organism.constitution import actor_access
                a2=r.ledger.actor('a')[1];idx=len(w2['material_claims'])
                source=historical_remunerated_contribution(w2,'a',idx,a2)
                self.assertIsNotNone(source)
                self.assertEqual(source['amounts'],{'paid':amount,'due':.25,'unpaid':round(.25-amount,5)})
                surface=actor_received_sign_surface(own[0])
                self.assertEqual(surface['own_contribution_amounts'],source['amounts'])
                self.assertFalse(set(surface)&{'wage_claim_index','acquired_contribution_basis_ref','practice_ref','contract_ref'})
                for cut in ('allocation','practice','accepted','sign','amount_tags','stripped_receipt'):
                    ww,aa=deepcopy(w2),deepcopy(a2)
                    if cut=='allocation':ww['historical_time_allocations']=[]
                    elif cut=='practice':aa['practice_exposures']=[]
                    elif cut=='accepted':ww['public_history']=[e for e in ww['public_history'] if e['action']!='ACCEPT_WORK_TERMS']
                    elif cut=='sign':ww['cues']=[q for q in ww['cues'] if q['id']!=source['payment_sign_ref']]
                    elif cut=='amount_tags':next(q for q in ww['cues'] if q['id']==source['payment_sign_ref'])['tags'].append('paid:999')
                    else:
                        q=next(q for q in ww['cues'] if q['id']==source['payment_sign_ref']);q.pop('acquired_contribution_basis_ref');q.pop('wage_claim_index');q.pop('own_contribution_amounts');q['tags'].remove('historically_bound_contribution_payment')
                    self.assertIsNone(historical_remunerated_contribution(ww,'a',idx,aa),cut)
                    if cut=='stripped_receipt':
                        from um_sorok_organism.world import project_recursive_actor_sign
                        self.assertIsNone(project_recursive_actor_sign(ww,aa,q,'home'))
                        # Whole-state relief qualification now refuses the
                        # malformed objective estate rather than letting a
                        # forged earning confer a contribution opportunity.
                        if ww['accounts'].get('a',0)>=.25:
                            with self.assertRaisesRegex(ValueError,'R19_UNQUALIFIED_REMUNERATED_WAGE_PROVENANCE'):actor_access(aa,ww)
                        else:self.assertFalse(any(q['id']==source['payment_sign_ref'] for q in actor_access(aa,ww).cues))
                opts=alternatives(w2,a2,actor_access(a2,w2),RESERVE)
                self.assertEqual(len(opts),1)
                self.assertEqual(opts[0]['earned_cash_basis']['amount'],amount)
                if mode=='reserve' or arrears:
                    stage['choice']=None;stage['reserve']=True
                    self.assertEqual(r.step('a')['status'],'PERFORMED');stage['reserve']=False
                    w3=r.ledger.world()[1];lots=history(w3)[0]
                    self.assertEqual(len(lots),1)
                    self.assertEqual(next(iter(lots.values()))['balance'],amount)
                    self.assertAlmostEqual(w3['accounts']['a'],w['accounts']['a'])
            if coarse_standing:
                from um_sorok_organism.standing_earned import PLEDGE,BASIS,SLICES
                from um_sorok_organism.household_reproduction import _history,next_household_boundary
                from um_sorok_organism.labor_dependency import _uncommitted_paid_wage,qualified_aggregate_remunerated_contribution
                stage['choice']=None;r.step('a',requested_action='REST')
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                stage['household_op']=PLEDGE;self.assertEqual(r.step('a')['status'],'PERFORMED');stage['household_op']=None
                pledge=r.ledger.world()[1]['household_support_history'][-1]
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                opening=r.ledger.world()[1];start=opening['clock'];idx=len(opening['material_claims'])
                self.assertEqual(next_household_boundary(opening,1)['at'],pledge['first_due'])
                ref=r.register_historical_routine_source({'kind':'QUALIFIED_WAGE_LABOR','actor':'a','location':'home','operation':'SING',
                    'remunerated_project_ref':pid,'prior_contribution_claim_index':idx,'start_clock':start,'end_clock':start+1,
                    'max_hours_per_active_day':8,'description':'Actual paid window at household due boundary'})['source_ref']
                stage['coarse_election']=True
                result=r.background(1,[],electing_actor_ids=['a']);ww=r.ledger.world()[1]
                wage=ww['wage_labor_periods'][-1];row=deepcopy(ww['household_support_history'][-1])
                pay=.25 if mode=='coarse_paid_standing_full' else .1
                self.assertEqual(wage['modeled_labor_hours'],8.)
                self.assertEqual((wage['actual_paid_model'],wage['wage_arrears']),(pay,round(.25-pay,5)))
                self.assertEqual((row['clock'],row['cash_paid']),(pledge['first_due'],pay))
                self.assertAlmostEqual(row['cash_unfunded'],.25-pay)
                self.assertEqual(row[BASIS]['eligible_paid'],pay)
                self.assertEqual(len(row[SLICES]),1)
                self.assertIn(wage['id'],row[SLICES][0]['source_key'])
                self.assertEqual(ww['accounts']['a'],.25)
                self.assertEqual(ww['accounts']['household-purse'],pay)
                self.assertEqual(_uncommitted_paid_wage(ww,ww['work_regimes']['home'],'a','home'),.25)
                self.assertIsNotNone(qualified_aggregate_remunerated_contribution(ww,wage,ww['clock']))
                self.assertEqual(ww['public_history'],opening['public_history'])
                self.assertEqual(result['period']['supported_practice_doses'],[])
                bad=deepcopy(ww);bad['historical_time_allocations'][-1].pop('remunerated_wage_period_witnesses')
                with self.assertRaises(ValueError):_history(bad)
                r.background(2,[]);ww=r.ledger.world()[1]
                self.assertEqual(ww['household_support_history'][-2],row)
                self.assertEqual(ww['household_support_history'][-1]['cash_paid'],0.)
                self.assertEqual(ww['accounts']['household-purse'],pay)
                self.assertAlmostEqual(sum(ww['accounts'].values()),initial_cash)
                self.assertTrue(r.verify()['valid']);return
            if coarse_paid:
                from um_sorok_organism.labor_dependency import qualified_aggregate_remunerated_contribution,_uncommitted_paid_wage,_qualified_debts
                from um_sorok_organism.earned_payment_review import aggregate_source
                from um_sorok_organism.standing_earned import _payment_rows
                stage['choice']=None
                if care_receipt:
                    stage['care_training']=True
                    for _ in range(3):self.assertEqual(r.step('a')['status'],'PERFORMED')
                    stage['care_training']=False
                    self.assertEqual(r.ledger.world()[1]['holdings']['a']['food'],3.)
                    self.assertEqual(len([q for p in r.ledger.actor('a')[1]['projects'] for q in p.get('recurrent_routines',[]) if q['operation']=='FEED']),1)
                r.step('a',requested_action='REST')
                opening=r.ledger.world()[1];start=opening['clock'];idx=len(opening['material_claims']);reg=opening['work_regimes']['home']
                envelope={'kind':'QUALIFIED_WAGE_LABOR','actor':'a','location':'home','operation':'SING','remunerated_project_ref':pid,
                    'prior_contribution_claim_index':idx,'start_clock':start,'end_clock':start+(5 if mode=='coarse_paid_elected_shortfall' and not period_continuation else 2),'max_hours_per_active_day':4,
                    'description':'Bounded fictional recurring paid vocal contribution, not daily consent'}
                before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(ValueError,'REMUNERATED_PERIOD_REQUIRES_ACTUAL_PRIOR_CONTRIBUTION'):
                    r.register_historical_routine_source({**envelope,'prior_contribution_claim_index':99999})
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                ref=r.register_historical_routine_source(envelope)['source_ref']
                proc={'kind':'QUALIFIED_WAGE_LABOR','actor':'a','location':'home','operation':'SING','remunerated_project_ref':pid,
                    'prior_contribution_claim_index':idx,'source_ref':ref,'hours_per_active_day':4.,'provisional_exposure_fraction':1.}
                before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(ValueError,'REMUNERATED_PERIOD_SOURCE_SCOPE_MISMATCH'):r.background(2,[{**proc,'operation':'WORK'}])
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                if mode in ('coarse_paid_elected','coarse_paid_abstain','coarse_paid_elected_shortfall'):
                    stage['coarse_election']=True
                    before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    with self.assertRaisesRegex(ValueError,'PROSPECTIVE_BASELINE_DUPLICATES'):
                        r.background(2,[proc],electing_actor_ids=['a'])
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                    result=r.background(2,[],electing_actor_ids=['a']);p=result['period'];ww=r.ledger.world()[1]
                    election,=result['prospective_course_policy_elections'];settlement,=result['prospective_course_material_settlements']
                    paid_option,=[q['option'] for q in election['issued_options'] if q['option'].get('remunerated_period_basis')]
                    outcome,=[q for q in settlement['outcomes'] if q['option_id']==paid_option['option_id']]
                    if mode=='coarse_paid_abstain':
                        self.assertEqual(outcome['status'],'NOT_ELECTED');self.assertEqual(p['processes'],[])
                        self.assertEqual(ww['accounts'],opening['accounts']);self.assertEqual(ww['public_history'],opening['public_history'])
                        self.assertTrue(r.verify()['valid']);return
                    self.assertEqual(outcome['status'],'ELECTED_AND_ALLOCATED')
                    self.assertEqual(outcome['effective_modeled_hours'],8.)
                    self.assertEqual(len([q for q in p['processes'] if q.get('ordinary_own_course_option_ref')==paid_option['option_id']]),1)
                else:p=r.background(2,[proc])['period'];ww=r.ledger.world()[1]
                wage=ww['wage_labor_periods'][-1];paid=.1 if mode in ('coarse_paid_shortfall','coarse_paid_elected_shortfall') else .25
                self.assertEqual((wage['modeled_labor_hours'],wage['wage_due_sourcefree_model'],wage['actual_paid_model'],wage['wage_arrears']),(8.,.25,paid,round(.25-paid,5)))
                self.assertEqual(wage['contribution_operation'],'SING');self.assertEqual(ww['public_history'],opening['public_history'])
                self.assertEqual(ww['sites']['home']['stock'],opening['sites']['home']['stock']);self.assertEqual(p['supported_practice_doses'],[])
                self.assertAlmostEqual(ww['accounts']['a']-opening['accounts']['a'],paid)
                self.assertAlmostEqual(sum(ww['accounts'].values()),initial_cash)
                self.assertIsNotNone(qualified_aggregate_remunerated_contribution(ww,wage,ww['clock']))
                review=aggregate_source(ww,'a',wage,ww['clock']);self.assertEqual(review['paid'],paid)
                self.assertAlmostEqual(_uncommitted_paid_wage(ww,reg,'a','home'),.25+paid)
                scope={'site':'home','controller':reg['controller'],'regime_ref':reg['id']}
                self.assertEqual([q['paid'] for q in _payment_rows(ww,'a',scope,start,ww['clock'])],[paid])
                if mode in ('coarse_paid_shortfall','coarse_paid_elected_shortfall'):self.assertEqual(len(_qualified_debts(ww,reg,ww['clock'])[0]),1)
                for cut in ('source','prior','allocation','reserve'):
                    bad=deepcopy(ww)
                    if cut=='source':bad['routine_source_registry'].pop(ref)
                    elif cut=='prior':bad['cues']=[q for q in bad['cues'] if q['id']!=source['payment_sign_ref']]
                    elif cut=='allocation':bad['historical_time_allocations'][-1].pop('remunerated_wage_period_witnesses')
                    else:bad['historical_time_allocations'][-1]['simultaneous_body_reserve_claims']=[]
                    self.assertIsNone(qualified_aggregate_remunerated_contribution(bad,wage,ww['clock']))
                    with self.assertRaises(ValueError):aggregate_source(bad,'a',wage,ww['clock'])
                if mode=='coarse_paid_elected_shortfall':
                    from um_sorok_organism.prospective_course_statement import own_course_rows,received_course_history
                    a=r.ledger.actor('a')[1]
                    self.assertEqual(received_course_history(ww,a,'home',ref),[])
                    rows=own_course_rows(ww,'a','home',ww['clock']);rr,=[q for q in rows if q['source_ref']==ref]
                    self.assertEqual(rr['own_material_delivery'],{'wage_due_sourcefree_model':.25,'actual_paid_model':.1,'wage_arrears':.15})
                    if period_continuation:
                        if period_continuation not in ('unseen','checkpoint_unseen','checkpoint_qualified_unseen','checkpoint_transport_unseen','checkpoint_principal_unseen'):
                            self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=nref)['status'],'PERFORMED')
                        else:self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
                        opening=r.ledger.world()[1];aa=r.ledger.actor('a')[1];now=opening['clock']
                        self.assertGreaterEqual(now,opening['routine_source_registry'][ref]['through_clock'])
                        self.assertEqual(bool(received_course_history(opening,aa,'home',ref)),period_continuation not in ('unseen','checkpoint_unseen','checkpoint_qualified_unseen','checkpoint_transport_unseen','checkpoint_principal_unseen'))
                        nextref=r.register_historical_routine_source({**envelope,'start_clock':now,'end_clock':now+2,
                            'description':'Independently registered successor paid cultural window'})['source_ref']
                        from um_sorok_organism.prospective_course_statement import received_predecessor_remunerated_courses
                        from um_sorok_organism.release_course_election import remunerated_period_options
                        opening=r.ledger.world()[1];aa=r.ledger.actor('a')[1]
                        opt,=remunerated_period_options(opening,aa,2)
                        self.assertEqual(opt['source_ref'],nextref)
                        related=received_predecessor_remunerated_courses(opening,aa,opt)
                        self.assertEqual(len(related),int(period_continuation not in ('unseen','checkpoint_unseen','checkpoint_qualified_unseen','checkpoint_transport_unseen','checkpoint_principal_unseen')))
                        self.assertEqual(received_predecessor_remunerated_courses(opening,r.ledger.actor('b')[1],opt),[])
                        self.assertEqual(received_predecessor_remunerated_courses(opening,aa,{**opt,'source_ref':ref}),[])
                        if related:
                            bad=deepcopy(aa);bad['evidence_paths']=[q for q in bad['evidence_paths']
                                if q['event']!=related[0]['received_predecessor_course']['statement_event_ref']]
                            self.assertEqual(received_predecessor_remunerated_courses(opening,bad,opt),[])
                        stage.update(successor_window=True,predecessor_ref=ref)
                        checkpoint=period_continuation.startswith('checkpoint_')
                        if checkpoint:
                            from modern_generation_port_r28 import ModernDevelopmentOwner,policy_check
                            from developmental_recursion.contracts import EventProposal,RecursionRefusal
                            rule={'scope':'ORDINARY_OWN','operation':'SING','course':'REMUNERATED_CULTURAL',
                                  'source_ref':nextref,'received_payment':{'relation':'PREDECESSOR','result':'SHORTFALL'}}
                            own={'actions':[{'action':'WAIT'}],'prospective_courses':[rule]}
                            qualified_cut=period_continuation.startswith('checkpoint_qualified_')
                            owner=ModernDevelopmentOwner(r,'a',str(Path(db).with_suffix('.checkpoint')),sourcefree_attested=True,
                                qualified_interval_cuts=qualified_cut)
                            generation=None
                            try:
                                before=owner.snapshot()
                                read={'kind':'ACTOR_PROSPECTIVE_COURSES','actor':'a','days':2}
                                context=owner.context([read])
                                inspected,=context['selected_exact_analytic_reads']
                                from um_sorok_organism.prospective_course_selection import prospective_course_packet
                                self.assertEqual(inspected['value'],prospective_course_packet(opening,aa,2))
                                self.assertEqual(inspected['source']['current_state'],before.state_hash)
                                self.assertEqual(owner.snapshot(),before)
                                with self.assertRaises(RecursionRefusal):owner.resolve_analytic_reads([{**read,'days':31}])
                                with self.assertRaises(RecursionRefusal):policy_check({'prospective_courses':[{**rule,'option_id':'forged'}]})
                                proposal=EventProposal('continued-paid-window',before.clock+3,'CONTINUE_ACTOR_LIFE',
                                    (owner.source_ref,),('a',),{'policies':{'a':own}}, {'mode':'ACTUAL','span':2})
                                remote=period_continuation.startswith(('checkpoint_transport_','checkpoint_principal_'))
                                if remote:
                                    from dataclasses import replace
                                    from modern_generation_port_r28 import ModernGeneration
                                    from um_sorok_organism.live_psychological_llm import ExplicitDevelopmentalCheckpointProvider
                                    from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
                                    from test_modern_generation_port_r28 import event,retro
                                    principal=period_continuation.startswith('checkpoint_principal_')
                                    profile=replace(DEEP,checkpoint_scaffold=True,checkpoint_principal_policy=True) if principal else SONNET
                                    calls=[]
                                    def wire(request):
                                        q=body(request);calls.append(q['mode'])
                                        if q['mode']=='TERMINAL':
                                            readback,=q['context']['selected_exact_analytic_reads']
                                            self.assertEqual(readback['request'],read)
                                            self.assertEqual(readback['value']['clock'],q['context']['clock'])
                                            self.assertFalse(any(x['option'].get('remunerated_period_basis') for x in readback['value']['options']))
                                            return reply(profile,{'retrospective':[[] for _ in q['previous']['events']] if principal else retro(q),'prospective':None})
                                        self.assertEqual(q['mode'],'BOOTSTRAP')
                                        self.assertIn('prospective_courses',system(request))
                                        self.assertIn('ACTOR_PROSPECTIVE_COURSES',system(request))
                                        self.assertEqual(q['context']['prospective_course_policy_contract']['maximum_rules'],8)
                                        # Choose by type and personally received history, not a
                                        # future option ID or hidden material state supplied by fixture.
                                        conditional={**own,'prospective_courses':[{k:v for k,v in rule.items() if k!='source_ref'}]}
                                        wait={'actions':[{'action':'WAIT'}],'formation':{'base':'NONE','rules':[]}}
                                        if principal:
                                            rows=[{'principal':'a','operation':'CONTINUE_ACTOR_LIFE','principal_policy':pol,'circumstances':{},
                                                   **({'span':2} if i==0 else {})}
                                                  for i,pol in enumerate([conditional,wait,wait])]
                                        else:
                                            ctx=q['context'];clock=ctx['clock']
                                            rows=[event(ctx,'paid-window',clock+3,'a',{'a':conditional},span=2),
                                                  event(ctx,'later-1',clock+4,'a',{'a':wait}),
                                                  event(ctx,'later-2',clock+5,'a',{'a':wait})]
                                        rows[-1]['circumstances']['next_analytic_reads']=[read]
                                        return reply(profile,{'retrospective':None,'prospective':rows})
                                    provider=ExplicitDevelopmentalCheckpointProvider(**opts(profile),sourcefree_checkpoint_attested=True,transport=wire)
                                    generation=ModernGeneration(owner,provider,Path(db).with_suffix('.batch'),Path(db).with_suffix('.cycle'))
                                    batch=generation.bootstrap()
                                    record=batch['records'][0]
                                    self.assertEqual(record['status'],'REALIZED')
                                    objective=record['objective'];consequences=record['consequences']
                                    self.assertEqual(len(batch['records']),3)
                                    self.assertTrue(all(row['objective']['attempt']=='WAIT' for row in batch['records']))
                                    generation.finish();generation.terminal_handoff()
                                    self.assertTrue(generation.engine.verify())
                                    self.assertEqual(calls,['BOOTSTRAP','TERMINAL'])
                                else:
                                    result=owner.realize('continued-paid-window',proposal,before)
                                    self.assertEqual(result.status,'REALIZED')
                                    self.assertEqual(owner.realize('continued-paid-window',proposal,before),result)
                                    objective=result.objective;consequences=result.consequences
                                successor=objective['interval'];segments=successor.get('segments',[successor])
                                self.assertEqual(consequences['local_semantic_tasks']['prospective_course_election'],len(segments))
                                self.assertEqual(consequences['conditional_routes'][
                                    'checkpoint_prospective_selected' if period_continuation in ('checkpoint_paid','checkpoint_qualified_paid','checkpoint_transport_paid','checkpoint_principal_paid') else 'checkpoint_prospective_abstained'],len(segments))
                                self.assertEqual(objective['attempt'],'WAIT')
                            finally:
                                if generation is not None:generation.close()
                                else:owner.close()
                        else:successor=r.background(2,[],electing_actor_ids=['a'])
                        ww2=r.ledger.world()[1]
                        self.assertEqual(ww2['accounts'],opening['accounts'])
                        if checkpoint:self.assertEqual(ww2['public_history'][:len(opening['public_history'])],opening['public_history'])
                        else:self.assertEqual(ww2['public_history'],opening['public_history'])
                        segments=successor.get('segments',[successor])
                        selected_paid=period_continuation in ('continue_paid','checkpoint_paid','checkpoint_qualified_paid','checkpoint_transport_paid','checkpoint_principal_paid')
                        for segment in segments:
                            p=segment['period'];settled,=segment['prospective_course_material_settlements']
                            statuses={q['source_ref']:q['status'] for q in settled['outcomes']}
                            self.assertEqual(statuses[nextref],'ELECTED_AND_ALLOCATED' if selected_paid else 'NOT_ELECTED')
                            if selected_paid or checkpoint:self.assertEqual(p['supported_practice_doses'],[])
                            else:self.assertEqual(p['supported_practice_doses'][0]['supported_hours'],2.)
                        wages=ww2['wage_labor_periods'][len(opening['wage_labor_periods']):]
                        self.assertEqual(len(wages),len(segments) if selected_paid else 0)
                        if selected_paid:
                            self.assertTrue(all(w['source_ref']==nextref and w['actual_paid_model']==0. for w in wages))
                            self.assertAlmostEqual(sum(w['wage_arrears'] for w in wages),.25)
                        self.assertTrue(r.verify()['valid']);return
                    if period_revision:
                        stage['period_review']=True
                        if period_revision=='forge':
                            from um_sorok_organism.development import InvalidDevelopment
                            before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                            with self.assertRaisesRegex(InvalidDevelopment,'LIVED_ROUTINE_REVISION_UNQUALIFIED_BASIS'):r.step('a')
                            self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                            self.assertTrue(r.verify()['valid']);return
                        self.assertEqual(r.step('a')['status'],'PERFORMED')
                        stage['period_review']=False
                    else:self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=nref)['status'],'PERFORMED')
                    ww=r.ledger.world()[1];a=r.ledger.actor('a')[1]
                    received,=received_course_history(ww,a,'home',ref)
                    self.assertEqual(received['course'],rr)
                    self.assertEqual(received_course_history(ww,r.ledger.actor('b')[1],'home',ref),[])
                    bad=deepcopy(ww);bad['historical_time_allocations'][-1].pop('remunerated_wage_period_witnesses')
                    with self.assertRaises(ValueError):own_course_rows(bad,'a','home',bad['clock'])
                    # The subsequent actual choice receives the prior paid
                    # shortfall only through the actor's own inspection.
                    stage['coarse_after_receipt']=True
                    if care_checkpoint:
                        from modern_generation_port_r28 import ModernDevelopmentOwner,policy_check,bind_prospective_policy
                        from developmental_recursion.contracts import EventProposal,RecursionRefusal
                        from um_sorok_organism.prospective_course_selection import prospective_course_packet
                        packet=prospective_course_packet(ww,a,2)
                        rule={'scope':'ORDINARY_OWN','operation':'FEED','course':'OTHER',
                              'recipient_ref':'b' if care_checkpoint=='wrong_child' else 'nadia',
                              'received_provision':{'result':'SHORTFALL' if care_checkpoint=='wrong_result' else 'FULL_DELIVERY'}}
                        care_option,=[q for q in packet['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                        self.assertEqual(care_option['particular_care_recipient_ref'],'nadia')
                        self.assertEqual(bind_prospective_policy([rule],packet),[care_option['option']['option_id']] if care_checkpoint=='match' else [])
                        bad=deepcopy(packet);next(q for q in bad['options'] if q['option']['option_id']==care_option['option']['option_id']).pop('own_received_course_history')
                        self.assertEqual(bind_prospective_policy([rule],bad),[])
                        with self.assertRaises(RecursionRefusal):policy_check({'prospective_courses':[{k:v for k,v in rule.items() if k!='recipient_ref'}]})
                        with self.assertRaises(RecursionRefusal):policy_check({'prospective_courses':[{**rule,'operation':'SING'}]})
                        owner=ModernDevelopmentOwner(r,'a',str(Path(db).with_suffix('.carecheckpoint')),sourcefree_attested=True)
                        try:
                            before=owner.snapshot()
                            own={'actions':[{'action':'WAIT'}],'prospective_courses':[rule,{'scope':'ORDINARY_OWN','operation':'SING','course':'OTHER'}]}
                            proposal=EventProposal('care-delivery-conditioned',before.clock+3,'CONTINUE_ACTOR_LIFE',
                                (owner.source_ref,),('a',),{'policies':{'a':own}},{'mode':'ACTUAL','span':2})
                            result=owner.realize('care-delivery-conditioned',proposal,before)
                            self.assertEqual(result.status,'REALIZED')
                            subsequent=result.objective['interval']
                        finally:owner.close()
                    else:subsequent=r.background(2,[],electing_actor_ids=['a'])
                    nextp=subsequent['period']
                    nextsettled,=subsequent['prospective_course_material_settlements']
                    outcomes={q['source_ref']:q['status'] for q in nextsettled['outcomes']}
                    self.assertEqual(outcomes[ref],'NOT_ELECTED')
                    elected_care=care_receipt and care_checkpoint not in ('wrong_child','wrong_result')
                    self.assertEqual(len(nextp['processes']),2 if elected_care else 1)
                    self.assertEqual(len([q for q in nextp['processes'] if q['kind']=='QUALIFIED_ROUTINE_PRACTICE']),1)
                    self.assertEqual(len(nextp['supported_practice_doses']),1)
                    self.assertEqual(nextp['supported_practice_doses'][0]['supported_hours'],1. if period_revision=='accept' and not care_receipt else 2.)
                    if elected_care:
                        after=r.ledger.world()[1]
                        care,=[q for q in after['material_provisioning_periods'] if q['id'] in nextp['material_feeding_period_refs']]
                        self.assertEqual(care['recipient'],'nadia')
                        self.assertEqual(care['requested_food_units'],1. if period_revision=='accept' else 2.)
                        self.assertEqual(care['consumed_food_units'],1.)
                        self.assertEqual(care['uncovered_food_units'],0. if period_revision=='accept' else 1.)
                        self.assertEqual(after['holdings']['a']['food'],0.)
                    elif care_receipt:
                        self.assertEqual(nextp['material_feeding_period_refs'],[])
                        self.assertEqual(r.ledger.world()[1]['holdings']['a']['food'],1.)
                    if period_revision:
                        from um_sorok_organism.prospective_course_statement import statement_revision_standing
                        aa=r.ledger.actor('a')[1]
                        routine,=[q for p in aa['projects'] for q in p.get('recurrent_routines',[]) if q['operation']==('FEED' if care_receipt else 'SING')]
                        revisions=routine.get('revisions',[])
                        self.assertEqual(len(revisions),int(period_revision=='accept'))
                        if revisions:
                            rev=revisions[0]
                            self.assertTrue(statement_revision_standing(r.ledger.world()[1],aa,rev))
                            linked=rev['basis']['own_course_statement_basis']['related_received_remunerated_course']
                            self.assertEqual(linked['course']['source_ref'],ref)
                            forged=deepcopy(rev);forged['basis']['own_course_statement_basis']['related_received_remunerated_course']['course']['own_material_delivery']['wage_arrears']=.5
                            self.assertFalse(statement_revision_standing(r.ledger.world()[1],aa,forged))
                            if care_receipt:
                                forged=deepcopy(rev);forged['basis']['own_course_statement_basis']['course']['own_care_recipient_ref']='b'
                                self.assertFalse(statement_revision_standing(r.ledger.world()[1],aa,forged))
                            bad=deepcopy(aa);bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=linked['statement_event_ref']]
                            self.assertFalse(statement_revision_standing(r.ledger.world()[1],bad,rev))
                    nextw=r.ledger.world()[1];self.assertEqual(nextw['accounts'],ww['accounts'])
                    self.assertEqual(nextw['wage_labor_periods'],ww['wage_labor_periods'])
                    if care_checkpoint:self.assertEqual(nextw['public_history'][:len(ww['public_history'])],ww['public_history'])
                    else:self.assertEqual(nextw['public_history'],ww['public_history'])
                self.assertTrue(r.verify()['valid']);return
            if wagecare:
                if crossaffect:
                    for phase in ('appraise','form'):
                        stage['affect_phase']=None;r.step('a',requested_action='REST');stage['affect_phase']=phase
                        self.assertEqual(r.step('a')['status'],'PERFORMED')
                    stage.update(affect_phase=None,choice=None);r.step('a',requested_action='REST')
                if not reverse:
                    stage.update(choice=None,wagecare=True);x=r.step('a');self.assertEqual((x['attempt'],x['status']),('CARE','PERFORMED'))
                    stage['wagecare']=False
                self.assertEqual(len(stage['wagecare_offers']),int(mode!='wagecare_unpaid'))
                aa=r.ledger.actor('a')[1];formed=mode in ('wagecare_withhold','wagecare_both','wagecare_reverse') or crossaffect or carewithhold;self.assertEqual('wage-care' in aa['forms'],formed)
                if formed:
                    from um_sorok_organism.historical_work_care import work_care_standing
                    b=aa['forms']['wage-care']['historical_formation']['work_care_basis'];self.assertTrue(work_care_standing(aa,b))
                    cut=deepcopy(aa);next(p for p in cut['evidence_paths'] if p['event']==b['work']['event_ref']).pop('singing_course_context')
                    self.assertFalse(work_care_standing(cut,b))
                    from um_sorok_organism.constitution import materialize,compose,actor_access
                    extra=deepcopy(aa);extra['projects'].append({'id':'other-care','object':'Other actual concern','means':['CARE'],'addressed_party_ref':'c','status':'active'})
                    ww=r.ledger.world()[1]
                    if not carewithhold:self.assertIn('wage-care',{f['id'] for f in compose(materialize(extra,ww),actor_access(extra,ww)).recruited})
                if care_period:
                    from um_sorok_organism.prospective_course_selection import prospective_course_packet
                    from um_sorok_organism.release_course_election import ordinary_own_course_options
                    ww=r.ledger.world()[1];aa=r.ledger.actor('a')[1]
                    packet=prospective_course_packet(ww,aa,2)
                    rows=[q for q in packet['options'] if q['option']['operation']=='CARE']
                    self.assertEqual(len(rows),int(not carewithhold))
                    self.assertEqual(len([q for q in ordinary_own_course_options(ww,aa,2) if q['operation']=='CARE']),len(rows))
                    if carewithhold:
                        proc=deepcopy(ww['routine_source_registry'][care_ref]['process'])
                        before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaisesRegex(ValueError,'PROSPECTIVE_BASELINE_DUPLICATES_ACQUIRED_CARE_SLOT'):
                            r.background(2,[proc],electing_actor_ids=['a'])
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                    stage['care_period_election']=True
                    result=r.background(2,[],electing_actor_ids=['a']);after=r.ledger.world()[1]
                    self.assertEqual(after['public_history'],ww['public_history'])
                    self.assertEqual(len([p for p in result['period']['processes'] if p['source_ref']==care_ref]),int(not carewithhold))
                    self.assertEqual(len(after.get('reproductive_labor_periods',[]))-len(ww.get('reproductive_labor_periods',[])),int(not carewithhold))
                    self.assertTrue(r.verify()['valid']);return
                if mode in ('wagecare_withhold','wagecare_both'):
                    from um_sorok_organism.prospective_course_selection import prospective_course_packet
                    from um_sorok_organism.release_course_election import resolve_ordinary_own_course_election
                    ww=r.ledger.world()[1];start=ww['clock'];idx=len(ww['material_claims'])
                    ref=r.register_historical_routine_source({'kind':'QUALIFIED_WAGE_LABOR','actor':'a','location':'home',
                        'operation':'SING','remunerated_project_ref':pid,'prior_contribution_claim_index':idx,
                        'start_clock':start,'end_clock':start+2,'max_hours_per_active_day':4,
                        'description':'Paid window after an actual care concern'})['source_ref']
                    ww=r.ledger.world()[1];aa=r.ledger.actor('a')[1]
                    packet=prospective_course_packet(ww,aa,2)
                    singing=[q['option'] for q in packet['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='SING']
                    self.assertTrue(any(not q.get('remunerated_period_basis') for q in singing))
                    paid=[q for q in singing if q.get('remunerated_period_basis')]
                    if mode=='wagecare_withhold':
                        self.assertEqual(paid,[])
                        proc={'kind':'QUALIFIED_WAGE_LABOR','actor':'a','location':'home','operation':'SING',
                            'remunerated_project_ref':pid,'prior_contribution_claim_index':idx,'source_ref':ref,
                            'hours_per_active_day':4.,'provisional_exposure_fraction':1.}
                        before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaisesRegex(ValueError,'PROSPECTIVE_BASELINE_DUPLICATES_REMUNERATED_WINDOW'):
                            r.background(2,[proc],electing_actor_ids=['a'])
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                    else:
                        q,=paid;self.assertEqual(q['particular_remunerated_care_status'],'UNRESOLVED_CONTRADICTION')
                        self.assertEqual({x['polarity'] for x in q['course_historical_currents'] if x.get('kind')=='ACQUIRED_REMUNERATED_CARE_CURRENT'},{'APPROACH','WITHHOLD'})
                        resolved,=resolve_ordinary_own_course_election(ww,aa,2,[q['option_id']])
                        self.assertEqual(resolved['source_ref'],ref)
                if carewithhold:
                    stage['raw_care_probe']=True;before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    with self.assertRaisesRegex(ValueError,'MODEL_SELECTED_PURPOSE_NOT_SITUATED_ELIGIBLE'):r.step('a')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                    stage.update(raw_care_probe=False,other_care_probe=True)
                    x=r.step('a');self.assertEqual((x['attempt'],x['status']),('CARE','PERFORMED'))
                    self.assertEqual(r.ledger.world()[1]['public_history'][-1]['target'],'c')
                    stage['other_care_probe']=False
                    r.step('a',requested_action='REST')
                stage['choice']='paid';before=r.ledger.world()[1]['accounts']['a'];x=r.step('a')
                blocked=mode in ('wagecare_withhold','wagecare_reverse','wagecare_affect_withhold')
                self.assertEqual(x['attempt'],'WAIT' if blocked else 'SING')
                self.assertEqual(r.ledger.world()[1]['accounts']['a']>before,not blocked)
                if mode=='wagecare_affect':
                    paidopt,=[q for q in offered if q.get('singing_course_context',{}).get('kind')=='REMUNERATED_SINGING']
                    self.assertEqual(paidopt['particular_remunerated_care_status'],'UNRESOLVED_CONTRADICTION')
                    self.assertEqual([q['orientation'] for q in paidopt['particular_remunerated_care_affect_sources']],['APPROACH'])
                    self.assertEqual([q['polarity'] for q in paidopt['course_historical_currents'] if q.get('kind')=='ACQUIRED_REMUNERATED_CARE_CURRENT'],['WITHHOLD'])
                stage['choice']='ordinary';before=r.ledger.world()[1]['accounts']['a'];x=r.step('a');self.assertEqual(x['attempt'],'SING');self.assertEqual(r.ledger.world()[1]['accounts']['a'],before)
                self.assertTrue(r.verify()['valid']);return
            if standing:
                from um_sorok_organism.standing_earned import PLEDGE,REVIEW as STANDING_REVIEW,BASIS,SLICES
                from um_sorok_organism.household_reproduction import _history,next_household_boundary
                from um_sorok_organism.labor_dependency import _uncommitted_paid_wage
                stage['choice']=None
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                stage['household_op']=PLEDGE
                x=r.step('a');self.assertEqual((x['attempt'],x['status']),(PLEDGE,'PERFORMED'))
                stage['household_op']=None
                pledge=r.ledger.world()[1]['household_support_history'][-1]
                self.assertEqual(r.ledger.world()[1]['accounts']['a'],.25)
                self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],0.)
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(next_household_boundary(r.ledger.world()[1],1)['at'],pledge['first_due'])
                stage['choice']='paid';x=r.step('a')
                self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'));stage['choice']=None
                ww=r.ledger.world()[1];row=deepcopy(ww['household_support_history'][-1])
                pay=.25 if mode=='standing_full' else .1
                self.assertEqual((row['clock'],row['cash_paid']), (pledge['first_due'],pay))
                self.assertAlmostEqual(row['cash_unfunded'],.25-pay)
                self.assertEqual(row[BASIS]['eligible_paid'],pay)
                self.assertEqual(len(row[SLICES]),1)
                index=len(ww['material_claims']);self.assertEqual(row[SLICES][0]['source_key'],index)
                self.assertEqual(ww['accounts']['a'],.25)
                self.assertEqual(ww['accounts']['household-purse'],pay)
                self.assertTrue(ww['public_history'][-1]['own_contribution_payment_cue_ref'])
                self.assertEqual(_uncommitted_paid_wage(ww,ww['work_regimes']['home'],'a','home'),.25)
                for cut in ('sign','allocation','contract'):
                    bad=deepcopy(ww)
                    if cut=='sign':bad['cues']=[q for q in bad['cues'] if q['id']!=ww['public_history'][-1]['own_contribution_payment_cue_ref']]
                    elif cut=='allocation':bad['historical_time_allocations']=[]
                    else:bad['public_history']=[q for q in bad['public_history'] if q['action']!='ACCEPT_WORK_TERMS']
                    with self.assertRaises(ValueError):_history(bad)
                # A fresh due window cannot silently recycle the first wage.
                if mode=='standing_repaid':
                    self.assertEqual(r.step('b',requested_action='BUY_FOOD')['status'],'PERFORMED')
                    self.assertEqual(r.ledger.world()[1]['wage_arrears_settlements'][-1]['paid_total'],.15)
                    self.assertEqual(r.step('a',requested_action='WAIT')['status'],'PERFORMED')
                else:r.background(2,[])
                ww=r.ledger.world()[1];last=ww['household_support_history'][-1]
                expected=.15 if mode=='standing_repaid' else 0.
                self.assertEqual(last['cash_paid'],expected);self.assertEqual(ww['household_support_history'][-2],row)
                self.assertEqual(ww['accounts']['a'],.25)
                self.assertAlmostEqual(ww['accounts']['household-purse'],pay+expected)
                self.assertEqual(last[BASIS]['eligible_paid'],expected)
                self.assertEqual(len(last[SLICES]),int(expected>0))
                if expected:self.assertTrue(last[SLICES][0]['source_key'].startswith('ACTUAL_ARREARS_REPAYMENT:'))
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                stage['household_op']=STANDING_REVIEW
                x=r.step('a');self.assertEqual((x['attempt'],x['status']),(STANDING_REVIEW,'PERFORMED'))
                stage['household_op']=None
                ww=r.ledger.world()[1]
                self.assertAlmostEqual(sum(ww['accounts'].values()),initial_cash)
                self.assertTrue(r.verify()['valid'])
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            if arrears:
                from um_sorok_organism.earned_household_cash import REQUEST,OFFER,ACCEPT,DECLINE,RESERVE,history
                from um_sorok_organism.earned_payment_review import REVIEW
                from um_sorok_organism.labor_dependency import _qualified_debts,_uncommitted_paid_wage
                stage['choice']=None
                original=deepcopy(w2['material_claims'][-1]);original_debt=deepcopy(w2['wage_arrears'][-1])
                reg=w2['work_regimes']['home']
                self.assertEqual(original_debt['amount'],.15)
                self.assertEqual(_qualified_debts(w2,reg,w2['clock'])[0][original_debt['id']]['paid'],0.)
                def choose(who,op,amount=None,expected=None):
                    stage.update(household_op=op,household_amount=amount)
                    x=r.step(who);self.assertEqual((x['attempt'],x['status']),(expected or op,'PERFORMED'))
                    stage['household_op']=None
                # Unpaid debt is not current cash. An independent purchase
                # from the same institution is the repayment's actual source.
                choose('a',REVIEW);choose('a',RESERVE,.15,expected='WAIT')
                self.assertEqual(r.step('b',requested_action='BUY_FOOD')['status'],'PERFORMED')
                w3=r.ledger.world()[1]
                self.assertEqual(w3['wage_arrears'][-1],original_debt)
                self.assertEqual(w3['material_claims'][source['claim_index']-1],original)
                self.assertEqual(w3['wage_arrears_settlements'][-1]['paid_total'],.15)
                self.assertAlmostEqual(w3['accounts']['a'],.15)
                self.assertEqual(float(_qualified_debts(w3,reg,w3['clock'])[0][original_debt['id']]['paid']),.15)
                choose('a',REVIEW);choose('a',RESERVE,.15)
                w3=r.ledger.world()[1];lots=history(w3)[0]
                self.assertEqual(sorted(v['balance'] for v in lots.values()),[.1,.15])
                self.assertEqual(_uncommitted_paid_wage(w3,reg,'a','home'),0.)
                self.assertEqual(len([q for q in w3['material_claims'] if q.get('contribution_operation')=='SING']),1)
                for cut in ('sign','practice','goods'):
                    bad=deepcopy(w3)
                    if cut=='sign':bad['cues']=[q for q in bad['cues'] if q['id']!=source['payment_sign_ref']]
                    elif cut=='practice':bad['historical_time_allocations']=[]
                    else:
                        bad['material_claims'][source['claim_index']-1].pop('actual_acquired_contribution_basis')
                        bad['material_claims'][source['claim_index']-1]['goods_produced']=1
                    with self.assertRaises(ValueError):_qualified_debts(bad,reg,bad['clock'])
                for value in (.1,.15):
                    choose('b',REQUEST,value);choose('a',OFFER,value)
                    self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],0. if value==.1 else .1)
                    choose('b',DECLINE if mode=='arrears_household_decline' and value==.15 else ACCEPT,value)
                w3=r.ledger.world()[1];accepted=mode=='arrears_household'
                self.assertAlmostEqual(w3['accounts']['household-purse'],.25 if accepted else .1)
                self.assertEqual(w3['sites']['home']['food'],0)
                self.assertEqual(r.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                x=r.step('b',requested_action='BUY_HOUSEHOLD_FOOD',object_ref='household')
                self.assertEqual(x['status'],'PERFORMED' if accepted else 'BLOCKED')
                self.assertEqual(r.step('b',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                if accepted:
                    self.assertEqual(r.step('b',requested_action='DELIVER_HOUSEHOLD_FOOD',object_ref='household')['status'],'PERFORMED')
                    before=r.ledger.actor('nadia')[1]['body']['nutrition']
                    self.assertEqual(r.step('b',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                    self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                w3=r.ledger.world()[1];self.assertAlmostEqual(sum(w3['accounts'].values()),initial_cash)
                self.assertEqual(w3['accounts']['household-purse'],0. if accepted else .1)
                history(w3);self.assertTrue(r.verify()['valid'])
            if mode in ('affect','affect_decline','affect_shortfall','affect_shortfall_approach'):
                for phase in ('appraise','form'):
                    stage['affect_phase']=None;r.step('a',requested_action='REST');stage['affect_phase']=phase
                    self.assertEqual(r.step('a')['status'],'PERFORMED')
                stage['affect_phase']=None;r.step('a',requested_action='REST')
                a2=r.ledger.actor('a')[1];forms=[f for e in a2['expectations'] for f in e.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')]
                self.assertEqual(len(forms),0 if mode=='affect_decline' else 2)
                if prospective_affect:
                    from um_sorok_organism.prospective_course_selection import prospective_course_packet
                    from um_sorok_organism.constitution import materialize,actor_access,compose
                    from dataclasses import asdict
                    ww=r.ledger.world()[1];start=ww['clock'];idx=len(ww['material_claims'])
                    ref=r.register_historical_routine_source({'kind':'QUALIFIED_WAGE_LABOR','actor':'a','location':'home',
                        'operation':'SING','remunerated_project_ref':pid,'prior_contribution_claim_index':idx,
                        'start_clock':start,'end_clock':start+2,'max_hours_per_active_day':4,
                        'description':'Independently offered period for already lived cultural livelihood'})['source_ref']
                    ww=r.ledger.world()[1];aa=r.ledger.actor('a')[1];access=actor_access(aa,ww)
                    packet=prospective_course_packet(ww,aa,2)
                    self.assertEqual(packet['accessible'],{k:v for k,v in asdict(access).items() if k!='inaccessible_count'})
                    self.assertEqual(packet['situated'],{k:v for k,v in asdict(compose(materialize(aa,ww),access)).items() if k!='candidate_actions'})
                    self.assertEqual(r.ledger.world()[1],ww);self.assertEqual(r.ledger.actor('a')[1],aa)
                    if prospective_affect=='checkpoint':
                        from modern_generation_port_r28 import ModernDevelopmentOwner,bind_prospective_policy,bind_checkpoint_expectation_sources
                        from developmental_recursion.contracts import EventProposal,RecursionRefusal
                        refs={}
                        for kind in ('UNPAID_SINGING','REMUNERATED_SINGING'):
                            ex=[e for e in aa['expectations'] if e.get('singing_course_context',{}).get('kind')==kind]
                            formed=[e for e in ex if e.get('affective_organizations')]
                            refs[kind]=(formed or ex)[0]['id']
                        paid={'scope':'ORDINARY_OWN','operation':'SING','course':'REMUNERATED_CULTURAL',
                              'course_affect_matches':[{'expectation_ref':refs['REMUNERATED_SINGING'],'orientation':'APPROACH'}]}
                        unpaid={'scope':'ORDINARY_OWN','operation':'SING','course':'OTHER',
                              'course_affect_matches':[{'expectation_ref':refs['UNPAID_SINGING'],'orientation':'WITHHOLD' if mode=='affect_shortfall_approach' else 'APPROACH'}]}
                        wrong=deepcopy(paid);wrong['course_affect_matches'][0]['expectation_ref']=refs['UNPAID_SINGING']
                        self.assertEqual(bind_prospective_policy([wrong],packet),[])
                        owner=ModernDevelopmentOwner(r,'a',str(Path(db).with_suffix('.affectcheckpoint')),sourcefree_attested=True)
                        try:
                            before=owner.snapshot()
                            own={'actions':[{'action':'WAIT'}],'prospective_courses':[paid,unpaid]}
                            request={'context':owner.context()};response={'prospective':[{'circumstances':{'policies':{'a':own}}}]}
                            self.assertEqual(bind_checkpoint_expectation_sources(request,response,owner),2)
                            bad=deepcopy(response);bad['prospective'][0]['circumstances']['policies']['a']['prospective_courses'][0]['course_affect_matches'][0]['expectation_ref']='unconstituted-future'
                            with self.assertRaises(RecursionRefusal):bind_checkpoint_expectation_sources(request,bad,owner)
                            proposal=EventProposal('affective-election',before.clock+3,'CONTINUE_ACTOR_LIFE',
                                (owner.source_ref,),('a',),{'policies':{'a':own}},{'mode':'ACTUAL','span':2})
                            result=owner.realize('affective-election',proposal,before)
                            self.assertEqual(result.status,'REALIZED');out=result.objective['interval']
                        finally:owner.close()
                    else:
                        stage['prospective_affect_election']=True
                        out=r.background(2,[],electing_actor_ids=['a']);stage['prospective_affect_election']=False
                        self.assertEqual(stage['prospective_affect_packet'],packet)
                    after=r.ledger.world()[1]
                    if prospective_affect=='checkpoint':self.assertEqual(after['public_history'][:len(ww['public_history'])],ww['public_history'])
                    else:self.assertEqual(after['public_history'],ww['public_history'])
                    wages=after.get('wage_labor_periods',[])[len(ww.get('wage_labor_periods',[])):]
                    self.assertEqual(len(wages),int(mode=='affect_shortfall_approach'))
                    if wages:
                        self.assertEqual(wages[0]['source_ref'],ref)
                        self.assertEqual((wages[0]['actual_paid_model'],wages[0]['wage_arrears']),(0.,.25))
                    doses=out['period']['supported_practice_doses']
                    self.assertEqual(len(doses),int(mode=='affect'))
                    if doses:self.assertEqual(doses[0]['supported_hours'],2.)
                    self.assertTrue(r.verify()['valid']);return
                stage['choice']='ordinary';r.plan('a')
                both={q['singing_course_context']['kind']:q for q in offered if q.get('singing_course_context')}
                self.assertEqual(set(both),{'UNPAID_SINGING','REMUNERATED_SINGING'})
                if mode!='affect_decline':
                    for kind,orientation in (('UNPAID_SINGING','APPROACH'),('REMUNERATED_SINGING','APPROACH' if mode=='affect_shortfall_approach' else 'WITHHOLD')):
                        self.assertEqual([f['course_orientation'] for f in both[kind]['course_affective_organizations'] if f['basis'].get('singing_course_context')],[orientation])
                    from um_sorok_organism.expectation_afterlife import annotate_singing_context
                    for f in forms:
                        ctx=f['basis']['singing_course_context'];bad=deepcopy(a2)
                        bad['evidence_paths']=[p for p in bad['evidence_paths'] if p.get('event')!=f['basis']['appraisal_event_ref']]
                        self.assertEqual(annotate_singing_context(bad,deepcopy(both[ctx['kind']]),'home'),[])
                        if ctx['kind']=='REMUNERATED_SINGING':
                            from um_sorok_organism.modality_history import FIELD
                            bad=deepcopy(a2)
                            p=next(p for p in bad['evidence_paths'] if p['event']==f['basis']['current_event_ref'])
                            p.pop(FIELD,None)
                            self.assertEqual(annotate_singing_context(bad,deepcopy(both[ctx['kind']]),'home'),[])
                else:self.assertFalse(any(q.get('course_affective_organizations') for q in both.values()))
            if spoken:
                from um_sorok_organism.expectation_afterlife import project_course_affect
                from um_sorok_organism.development import InvalidDevelopment
                from um_sorok_organism.modality_history import FIELD,LEXICAL_FIELD
                if spoken!='unseen':
                    at=r.ledger.world()[1]['clock']
                    r.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY','source_ref':'actual other speech encounter','paths':[{'observer':'a','source_actor':'b','location':'home','from_clock':at,'through_clock':at+5,'hearing':spoken!='blocked','sound_path':'blocked' if spoken=='blocked' else 'audible','visual':True,'light':'lit','sightline':'unobstructed','facing':'source'}]})
                self.assertEqual(r.step('b',requested_action='REST')['status'],'PERFORMED')
                stage.update(choice=None,speech=True,speech_offers=[])
                if spoken=='forge':
                    before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    with self.assertRaisesRegex(InvalidDevelopment,'COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY'):r.step('b')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                    self.assertTrue(r.verify()['valid']);return
                x=r.step('b');self.assertEqual((x['attempt'],x['status']),('SPEAK','PERFORMED'))
                stage['speech']=False
                self.assertEqual(len(stage['speech_offers']),2 if (spoken in ('accept','decline') or recursive_speech) and mode!='affect_decline' else 0)
                before=r.ledger.world()[1]['accounts']['a'];stage['choice']='probe'
                if spoken=='recursive_unexercised':r.step('a',requested_action='REST')
                else:self.assertEqual(r.step('a')['attempt'],'SING')
                self.assertAlmostEqual(r.ledger.world()[1]['accounts']['a']-before,.25 if spoken in ('accept','recursive_local','recursive_remote') or mode=='affect_decline' else 0.)
                aa=r.ledger.actor('a')[1];revs=[(e,q) for e in aa['expectations'] for q in e.get('course_value_revisions',[])]
                self.assertEqual(len(revs),int(spoken=='accept' or recursive_speech))
                if revs:
                    ex,rev=revs[0];b=rev['basis'];aff=next(f for f in ex['affective_organizations'] if f['id']==b['target_affect_ref'])
                    self.assertEqual(project_course_affect(aa,ex,aff)['course_orientation'],'APPROACH')
                    for cut in (LEXICAL_FIELD,FIELD,'received_event_source_analytic_only'):
                        bad=deepcopy(aa);next(p for p in bad['evidence_paths'] if p['event']==b['event_ref']).pop(cut,None)
                        be=next(e for e in bad['expectations'] if e['id']==ex['id']);bf=next(f for f in be['affective_organizations'] if f['id']==aff['id'])
                        self.assertEqual(project_course_affect(bad,be,bf)['course_orientation'],'WITHHOLD',cut)
                if recursive_speech:
                    stage.update(choice=None,speech_second=True)
                    site='workshop' if spoken=='recursive_remote' else 'home'
                    if site=='workshop':
                        for who in ('a','b'):self.assertEqual(r.step(who,requested_action='MOVE',object_ref=site)['status'],'PERFORMED')
                    self.assertEqual(r.step('b',requested_action='REST')['status'],'PERFORMED')
                    # A distinct local source cannot overlap the first finite
                    # auditory opening. Let actual ordinary time elapse.
                    if site=='home':
                        for _ in range(2):self.assertEqual(r.step('b',requested_action='REST')['status'],'PERFORMED')
                    at=r.ledger.world()[1]['clock']
                    r.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY','source_ref':'second actual lexical encounter','paths':[{'observer':'a','source_actor':'b','location':site,'from_clock':at,'through_clock':at+5,'hearing':True,'sound_path':'audible','visual':True,'light':'lit','sightline':'unobstructed','facing':'source'}]})
                    stage['speech']=True;self.assertEqual(r.step('b')['status'],'PERFORMED');stage.update(speech=False,speech_second=False)
                    aa=r.ledger.actor('a')[1];new=[(ex,q) for ex in aa['expectations'] for q in ex.get('course_value_revisions',[]) if q['basis'].get('related_exercised_affect_use')]
                    self.assertEqual(len(new),int(spoken!='recursive_unexercised'))
                    if new:
                        ex,q=new[0];basis=q['basis'];aff=next(f for f in ex['affective_organizations'] if f['id']==basis['target_affect_ref'])
                        self.assertEqual(project_course_affect(aa,ex,aff)['course_orientation'],'WITHHOLD')
                        if site=='workshop':self.assertEqual(basis['cross_setting_symbolic_reconstitution']['origin_lexical_exposure_ref'],b['lexical_exposure_ref'])
                        for ev in (basis['event_ref'],basis['related_exercised_affect_use']['event_ref'],b['event_ref']):
                            cut=deepcopy(aa);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=ev]
                            ce=next(p for p in cut['expectations'] if p['id']==ex['id']);cf=next(f for f in ce['affective_organizations'] if f['id']==aff['id'])
                            self.assertEqual(project_course_affect(cut,ce,cf)['course_orientation'],'APPROACH')
                    if site=='workshop':self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    for _ in range(3):r.step('a',requested_action='REST')
                    before=r.ledger.world()[1]['accounts']['a'];stage['choice']='counterpart_probe';self.assertEqual(r.step('a')['attempt'],'SING')
                    self.assertAlmostEqual(r.ledger.world()[1]['accounts']['a']-before,.25 if new else 0.)
                    self.assertTrue(r.verify()['valid']);return
            if articulation:
                from um_sorok_organism.expectation_afterlife import project_course_affect,annotate_singing_context
                from um_sorok_organism.development import InvalidDevelopment
                from um_sorok_organism.modality_history import FIELD
                old=deepcopy(r.ledger.actor('a')[1]['expectations'])
                if articulation!='unseen':
                    stage.update(choice=None,inspect_articulation='cultural-articulation')
                    if articulation=='forged':
                        before=(r.ledger.world(),r.ledger.actors())
                        with self.assertRaisesRegex(InvalidDevelopment,'COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY'):r.step('a')
                        self.assertEqual((r.ledger.world(),r.ledger.actors()),before)
                        self.assertTrue(r.verify()['valid']);return
                    self.assertEqual(r.step('a')['status'],'PERFORMED')
                    stage['inspect_articulation']=False
                    self.assertEqual(len(stage['articulation_offers']),0 if articulation in ('irrelevant','noformation') else 2)
                before=r.ledger.world()[1]['accounts']['a']
                if portable=='unexercised' or generativity in ('unexercised','feed_unexercised'):
                    stage['choice']=None;self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
                else:
                    stage['choice']='probe';self.assertEqual(r.step('a')['attempt'],'SING')
                self.assertAlmostEqual(r.ledger.world()[1]['accounts']['a']-before,.25 if articulation in ('accept','noformation') and portable!='unexercised' and generativity not in ('unexercised','feed_unexercised') else 0.)
                a3=r.ledger.actor('a')[1]
                revisions=[(e,q) for e in a3['expectations'] for q in e.get('course_value_revisions',[])]
                self.assertEqual(len(revisions),int(articulation=='accept'))
                previous={f['id']:f for e in old for f in e.get('affective_organizations',[])}
                self.assertEqual({f['id']:f for e in a3['expectations'] for f in e.get('affective_organizations',[])},previous)
                if revisions:
                    ex,rev=revisions[0];b=rev['basis']
                    aff=next(f for f in ex['affective_organizations'] if f['id']==b['target_affect_ref'])
                    self.assertEqual(project_course_affect(a3,ex,aff)['course_orientation'],'APPROACH')
                    for cut in ('receipt','sensory','other'):
                        bad=deepcopy(a3)
                        if cut=='receipt':bad['notice_exposures']=[n for n in bad['notice_exposures'] if n['id']!=b['notice_exposure_ref']]
                        elif cut=='sensory':next(p for p in bad['evidence_paths'] if p['event']==b['event_ref']).pop(FIELD,None)
                        else:next(f for e in bad['expectations'] for f in e.get('affective_organizations',[]) if f['id']==b['related_affect_ref'])['personal_sense']='different source'
                        be=next(e for e in bad['expectations'] if e['id']==ex['id'])
                        bf=next(f for f in be['affective_organizations'] if f['id']==aff['id'])
                        self.assertEqual(project_course_affect(bad,be,bf)['course_orientation'],'WITHHOLD')
            if portable:
                stage['choice']=None
                from um_sorok_organism.expectation_afterlife import exercised_affect_source_rows
                aa=r.ledger.actor('a')[1];clock=r.ledger.world()[1]['clock']
                used=[q for q in exercised_affect_source_rows(aa,'home',clock+1) if q.get('exercised_course_revision_receipt')]
                self.assertEqual(len(used),0 if portable=='unexercised' else 1)
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                if portable!='unseen':
                    stage['inspect_articulation']='later-articulation'
                    self.assertEqual(r.step('a')['status'],'PERFORMED')
                    stage['inspect_articulation']=False
                    self.assertEqual(len(stage['articulation_offers']),0 if portable=='unexercised' else 1)
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                before=r.ledger.world()[1]['accounts']['a']
                stage['choice']='counterpart_probe'
                self.assertEqual(r.step('a')['attempt'],'SING')
                self.assertAlmostEqual(r.ledger.world()[1]['accounts']['a']-before,.25 if portable=='accept' else 0.)
                aa=r.ledger.actor('a')[1]
                revs=[(e,q) for e in aa['expectations'] for q in e.get('course_value_revisions',[])]
                self.assertEqual(len(revs),2 if portable=='accept' else 1)
                self.assertEqual({f['id']:f for e in aa['expectations'] for f in e.get('affective_organizations',[])},previous)
                if portable=='accept':
                    ex,rev=next((e,q) for e,q in revs if q['basis'].get('cross_setting_symbolic_reconstitution'))
                    b=rev['basis'];use=b['related_exercised_affect_use']
                    self.assertEqual(b['cross_setting_symbolic_reconstitution']['origin_location'],'home')
                    self.assertEqual(b['cross_setting_symbolic_reconstitution']['new_encounter_location'],'workshop')
                    aff=next(f for f in ex['affective_organizations'] if f['id']==b['target_affect_ref'])
                    self.assertEqual(project_course_affect(aa,ex,aff)['course_orientation'],'WITHHOLD')
                    for cut in ('use','new_sensory','origin_notice'):
                        bad=deepcopy(aa)
                        if cut=='use':
                            next(p for p in bad['evidence_paths'] if p['event']==use['event_ref']).pop('selected_exercised_affect_candidates_analytic_only',None)
                        elif cut=='new_sensory':
                            next(p for p in bad['evidence_paths'] if p['event']==b['event_ref']).pop(FIELD,None)
                        else:
                            bad['notice_exposures']=[q for q in bad['notice_exposures'] if q['id']!=b['cross_setting_symbolic_reconstitution']['origin_notice_exposure_ref']]
                        be=next(e for e in bad['expectations'] if e['id']==ex['id'])
                        bf=next(f for f in be['affective_organizations'] if f['id']==aff['id'])
                        self.assertEqual(project_course_affect(bad,be,bf)['course_orientation'],'APPROACH',cut)
            if feeding:
                from um_sorok_organism.historical_formation import historical_form_standing
                from um_sorok_organism.development import InvalidDevelopment
                stage['choice']=None
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                # Actual prior practice makes the repeat course available. Its
                # external initiation is explicitly not credited as actor choice.
                self.assertEqual(r.step('a',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                stage.update(generation=True,feed_generation=True)
                if generativity=='feed_wrong_target':
                    before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    with self.assertRaisesRegex(InvalidDevelopment,'PORTABLE_EXERCISED_AFFECT_REQUIRES_LOCAL_RECEIVING_MEANS'):r.step('a')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before);self.assertTrue(r.verify()['valid']);return
                x=r.step('a');self.assertEqual((x['attempt'],x['status']),('FEED','PERFORMED'))
                stage.update(generation=False,feed_generation=False)
                self.assertEqual(len(stage['generation_offers']),0 if generativity=='feed_unexercised' else 1)
                aa=r.ledger.actor('a')[1];formed=generativity=='feed_accept'
                self.assertEqual('care-after-song' in aa['forms'],formed)
                if formed:
                    form=aa['forms']['care-after-song'];self.assertTrue(historical_form_standing(aa,form))
                    use=form['historical_formation']['exercised_affect_use']['cross_setting_exercised_symbolic_affect']
                    self.assertEqual(use['receiving_counterpart'],'nadia')
                    bad=deepcopy(aa);bad['performed_feeding_events']=[q for q in bad['performed_feeding_events'] if q['id']!=use['actual_feeding_receipt_ref']]
                    self.assertFalse(historical_form_standing(bad,form))
                # Allow actual ordinary bodily metabolism, rather than forcing
                # a nutrition increase beyond the saturated ceiling.
                r.background(2)
                if formed:
                    situated=r.situated('a')
                    self.assertTrue(any(q.get('project_id')=='feed-after-song' for o in situated['candidate_actions'] for q in o.get('practical_alternatives',[])))
                stage['generation_later']=True;before=r.ledger.actor('nadia')[1]['body']['nutrition'];x=r.step('a')
                self.assertEqual((x['attempt'],x['status']),('FEED' if formed else 'WAIT','PERFORMED'))
                if formed:self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                self.assertEqual(r.ledger.world()[1]['sites']['workshop']['food'],0. if formed else 1.)
                stage.update(generation_later=False,action='WAIT')
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                for _ in range(4):r.step('a',requested_action='REST')
            elif generativity:
                from um_sorok_organism.historical_formation import historical_form_standing
                stage['choice']=None;stage['action']='REST'
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                stage['generation']=True
                if generativity=='forge':
                    before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    with self.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_EXERCISED_AFFECT_SOURCE'):r.step('a')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                    self.assertTrue(r.verify()['valid']);return
                x=r.step('a');self.assertEqual((x['attempt'],x['status']),('REST','PERFORMED'))
                stage['generation']=False
                self.assertEqual(len(stage['generation_offers']),0 if generativity in ('unexercised','feed_unexercised') else 1)
                aa=r.ledger.actor('a')[1];formed=generativity=='accept'
                self.assertEqual('room-after-song' in aa['forms'],formed)
                if formed:
                    form=aa['forms']['room-after-song'];self.assertTrue(historical_form_standing(aa,form))
                    use=form['historical_formation']['exercised_affect_use']
                    self.assertEqual(use['location'],'home')
                    self.assertEqual(use['cross_setting_exercised_symbolic_affect']['receiving_location'],'workshop')
                    for ev in (use['event_ref'],use['cross_setting_exercised_symbolic_affect']['receiving_event_ref']):
                        bad=deepcopy(aa);bad['evidence_paths']=[p for p in bad['evidence_paths'] if p['event']!=ev]
                        self.assertFalse(historical_form_standing(bad,form))
                stage['generation_later']=True;x=r.step('a')
                self.assertEqual((x['attempt'],x['status']),('REST' if formed else 'WAIT','PERFORMED'))
                stage['generation_later']=False;stage['action']='WAIT'
                self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            if standing:
                # The longer material history has exhausted bodily capacity. Recover
                # through actual rest before testing the independent contract gate.
                for _ in range(4):self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
            self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')
            if qualified:
                stage.update(choice=None,action='WITHDRAW_FROM_WAGE_WORK');self.assertEqual(r.step('a')['status'],'PERFORMED')
                stage.update(choice='ordinary',action='WAIT');self.assertEqual(r.step('a')['attempt'],'SING');self.assertFalse(any(q['grounds_status']=='ACTOR_LOCAL_REMUNERATED_CONTRIBUTION' for q in offered))
            self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
        finally:r.close()
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_paid_unpaid_declined_untrained_and_shortfall(self):
        with TemporaryDirectory() as d:
            for mode in ('paid','unpaid','decline','no_training','shortfall','reserve'):
                with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)

    def test_paid_and_unpaid_affective_significance_remain_distinct(self):
        with TemporaryDirectory() as d:
            for mode in ('affect','affect_decline','affect_shortfall','affect_shortfall_approach'):
                with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)

    def test_prospective_period_election_receives_distinct_acquired_course_meanings(self):
        with TemporaryDirectory() as d:
            for mode in ('affect','affect_decline','affect_shortfall_approach'):
                with self.subTest(mode=mode):self.arm(Path(d)/mode,mode,prospective_affect=True)

    def test_checkpoint_prospective_affect_guards_preserve_distinct_course_meaning(self):
        with TemporaryDirectory() as d:
            for mode in ('affect','affect_decline','affect_shortfall_approach'):
                with self.subTest(mode=mode):self.arm(Path(d)/mode,mode,prospective_affect='checkpoint')

    def test_public_articulation_optional_reconstitution_with_actual_earnings(self):
        with TemporaryDirectory() as d:
            for arm in ('accept','abstain','irrelevant','unseen','noformation','forged'):
                with self.subTest(arm=arm):self.arm(Path(d)/arm,'affect_decline' if arm=='noformation' else 'affect',arm)

    def test_exercised_symbolic_reconstitution_becomes_ingredient_elsewhere(self):
        with TemporaryDirectory() as d:
            for arm in ('accept','abstain','unexercised','unseen'):
                with self.subTest(arm=arm):self.arm(Path(d)/arm,'affect','accept',arm)

    def test_exercised_symbolic_affect_generates_distinct_local_purpose(self):
        with TemporaryDirectory() as d:
            for arm in ('accept','abstain','unexercised','forge'):
                with self.subTest(arm=arm):self.arm(Path(d)/arm,'affect','accept',generativity=arm)

    def test_remunerated_cultural_arrears_fund_independent_household_reproduction(self):
        with TemporaryDirectory() as d:
            for mode in ('arrears_household','arrears_household_decline'):
                with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)

    def test_trained_contribution_and_repayment_at_actual_standing_due_cuts(self):
        with TemporaryDirectory() as d:
            for mode in ('standing_full','standing_partial','standing_repaid'):
                with self.subTest(mode=mode):self.arm(Path(d)/mode,mode)

    def test_independently_spoken_articulation_reconstitutes_received_course(self):
        with TemporaryDirectory() as d:
            for mode,spoken in (('affect','accept'),('affect','decline'),('affect','blocked'),('affect','unseen'),('affect','forge'),('affect_decline','decline')):
                with self.subTest(mode=mode,spoken=spoken):self.arm(Path(d)/(mode+'-'+spoken),mode,spoken=spoken)

    def test_exercised_symbolic_affect_generates_particular_care_undertaking(self):
        with TemporaryDirectory() as d:
            for arm in ('feed_accept','feed_abstain','feed_unexercised','feed_wrong_target'):
                with self.subTest(arm=arm):self.arm(Path(d)/arm,'affect','accept',generativity=arm)

    def test_remunerated_singing_care_concern_does_not_inhibit_unpaid_song(self):
        with TemporaryDirectory() as d:
            for arm in ('wagecare_withhold','wagecare_both','wagecare_decline','wagecare_unpaid','wagecare_reverse','wagecare_reverse_decline','wagecare_affect','wagecare_affect_withhold','wagecare_carewithhold'):
                with self.subTest(arm=arm):self.arm(Path(d)/arm,arm)

    def test_actual_spoken_revision_exercised_before_second_lexical_encounter(self):
        with TemporaryDirectory() as d:
            for arm in ('recursive_local','recursive_remote','recursive_unexercised'):
                with self.subTest(arm=arm):self.arm(Path(d)/arm,'affect',spoken=arm)

    def test_elected_paid_cultural_period_supports_household_at_same_due_boundary(self):
        with TemporaryDirectory() as d:
            for arm in ('coarse_paid_standing_full','coarse_paid_standing_partial'):
                with self.subTest(arm=arm):self.arm(Path(d)/arm,arm)

    def test_bounded_remunerated_cultural_period_uses_actual_acquired_course(self):
        with TemporaryDirectory() as d:
            for arm in ('coarse_paid_full','coarse_paid_shortfall','coarse_paid_elected','coarse_paid_abstain','coarse_paid_elected_shortfall'):
                with self.subTest(arm=arm):self.arm(Path(d)/arm,arm)

    def test_received_paid_shortfall_can_reorganize_distinct_unpaid_practice(self):
        with TemporaryDirectory() as d:
            for arm in ('accept','abstain','forge'):
                with self.subTest(arm=arm):
                    self.arm(Path(d)/arm,'coarse_paid_elected_shortfall',period_revision=arm)

    def test_received_paid_shortfall_and_particular_care_can_reorganize_feeding(self):
        with TemporaryDirectory() as d:
            for arm in ('accept','abstain','forge'):
                with self.subTest(arm=arm):
                    self.arm(Path(d)/arm,'coarse_paid_elected_shortfall',period_revision=arm,care_receipt=True)

    def test_checkpoint_can_condition_particular_feeding_on_own_delivery_receipt(self):
        with TemporaryDirectory() as d:
            for arm in ('match','wrong_child','wrong_result'):
                with self.subTest(arm=arm):
                    self.arm(Path(d)/arm,'coarse_paid_elected_shortfall',period_revision='abstain',care_receipt=True,care_checkpoint=arm)

    def test_expired_paid_window_history_can_inform_distinct_successor_election(self):
        with TemporaryDirectory() as d:
            for arm in ('continue_paid','continue_unpaid','unseen'):
                with self.subTest(arm=arm):
                    self.arm(Path(d)/arm,'coarse_paid_elected_shortfall',period_continuation=arm)

    def test_checkpoint_actor_local_period_election_uses_received_predecessor(self):
        with TemporaryDirectory() as d:
            for arm in ('checkpoint_paid','checkpoint_unseen','checkpoint_qualified_paid','checkpoint_qualified_unseen'):
                with self.subTest(arm=arm):
                    self.arm(Path(d)/arm,'coarse_paid_elected_shortfall',period_continuation=arm)

    def test_native_and_principal_checkpoint_transports_elect_actual_periods(self):
        with TemporaryDirectory() as d:
            for arm in ('checkpoint_transport_paid','checkpoint_transport_unseen','checkpoint_principal_paid','checkpoint_principal_unseen'):
                with self.subTest(arm=arm):
                    self.arm(Path(d)/arm,'coarse_paid_elected_shortfall',period_continuation=arm)

    def test_h579_particular_care_current_gates_elected_period(self):
        for mode in ('wagecare_both','wagecare_carewithhold','wagecare_decline'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode,care_period=True)
