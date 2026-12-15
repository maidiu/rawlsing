"""M1 RŪḤ: successor contrast to C R29 at 1bfeb146, preserving its adverse."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.slow_recurrence import situated_recurrence_context

class RepeatedConfiguration(unittest.TestCase):
    def arm(self,polarity,form_mode=None,symbolic_mode=None,participation_mode=None,cross_mode=None,recursive_mode=None,competition=False,care_mode=None,inhabited=None,revised=False,generic_shared=False,ordinary_target=False,nonverbal=False):
        packets=[];counts=[];mediation=[];history=[];formation_offers=[]
        recognition_offers=[]
        phase={'speech':False,'words':'Quiet need not be something you earn.'}
        def cb(task,p):
            if task=='expression':
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                    return {'task':task,'speech':phase['words']}
                return {'task':task,'surface':'An ordinary interval.'}
            aid=p.get('actor',{}).get('id')
            if symbolic_mode and aid=='b':
                if task!='actor_attempt':return {'task':task,'candidates':[]}
                if not phase['speech']:return {'task':task,'action':'WAIT'}
                if nonverbal:return {'task':task,'action':'SING'}
                if symbolic_mode=='unaddressed':
                    return {'task':task,'action':'SPEAK','speech_intent':'Say a thought aloud.'}
                q,=[q for q in p.get('addressed_lexical_options',[]) if
                    q['world_request'].get('addressed_party_ref')=='a' and q.get('project_id') is None]
                return {'task':task,'practical_option_id':q['option_id'],'speech_intent':'Speak to A.'}
            if task=='actor_attempt':
                if phase.get('participation') in ('travel_inspect','travel_move'):
                    from um_sorok_organism.practical_inquiry import PUBLIC_DESTINATION_GROUND
                    inspect=phase['participation']=='travel_inspect'
                    q,=[o for o in p['practical_options'] if o.get('grounds_status')==
                        ('ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE' if inspect else PUBLIC_DESTINATION_GROUND)
                        and o['world_request']['material_object_ref']==('public-hall-direction' if inspect else 'hall')]
                    return {'task':task,'practical_option_id':q['option_id']}
                if phase.get('participation') in ('elect','inhabited_elect'):
                    choices=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                             if o['operation']=='REST' and q['source_form_ref']=='recurrent-tension']
                    self.assertEqual(len(choices),1)
                    o,q=choices[0]
                    if participation_mode=='omit':return {'task':task,'practical_option_id':o['option_id']}
                    return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                if phase.get('participation')=='revise':return {'task':task,'action':'REST'}
                if phase.get('participation')=='second_elect':
                    choices=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                             if o['operation']=='EAT' and q['source_form_ref']=='symbolic-meal']
                    self.assertEqual(len(choices),1)
                    o,q=choices[0]
                    return {'task':task,'practical_option_id':o['option_id'],**(
                        {} if recursive_mode=='omit' else {'historical_form_exercise_ref':q['id']})}
                if phase.get('participation')=='second_receive':return {'task':task,'action':'REST'}
                if phase.get('participation')=='second_probe':
                    return {'task':task,'action':'REST' if any('symbolic-rest' in o.get('basis',[])
                            for o in p['options'] if o['action']=='REST') else 'WAIT'}
                if phase.get('participation')=='receive':
                    if care_mode:
                        o,=[q for q in p['practical_options'] if q['operation']=='CARE'
                            and q.get('project_id')=='particular-care'
                            and q['world_request'].get('addressed_party_ref')=='nadia']
                        return {'task':task,'practical_option_id':o['option_id']}
                    return {'task':task,'action':'EAT'}
                if phase.get('participation')=='probe':
                    return {'task':task,'action':'EAT' if any('symbolic-meal' in o.get('basis',[])
                            for o in p['options'] if o['action']=='EAT') else 'WAIT'}
                if form_mode and len(packets)>=25:
                    currents=[q for o in p['options'] if o['action']=='REST'
                              for q in o.get('opposed_currents',{}).get('withhold',[])]
                    return {'task':task,'action':'WAIT' if 'recurrent-tension' in currents else 'REST'}
                return {'task':task,'action':'REST'}
            e=p['experience'];t=e['clock']
            if phase.get('second_address') and e.get('status')=='OBSERVED':
                offers=p.get('historically_possible_symbolic_recognitions',[])
                q,target=next((q,x) for q in offers for x in q['targets'] if x['form_ref']=='symbolic-meal')
                self.assertEqual(q['received_words'],phase['words'])
                self.assertEqual(target['target_formation_kind'],'SYMBOLIC_PARTICIPATION')
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'form':{'id':'meal-articulation','kind':'MEDIATOR','content':'I can attend to myself without earning permission.',
                            'cues':['speech'],'scope':{'locations':['home']},'enables':[],'access':'articulated'},
                    'source_links':[{'source_form_ref':'symbolic-meal','relation':'RECRUITS','direction':'FROM_NEW_FORM'}],
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                        'prior_episode_refs':[target['origin_episode_ref']],'source_form_refs':['symbolic-meal'],
                        'retain_current_receipt_witness':True,'symbolic_recognition_basis_ref':q['id']}}]}
            if phase.get('participation')=='second_receive':
                offers=[q for q in p.get('historically_possible_symbolic_participations',[])
                        if q['target_ref']=='symbolic-meal' and q['mediator_ref']=='meal-articulation']
                if recursive_mode=='omit':
                    self.assertFalse(offers);return {'task':task,'candidates':[]}
                self.assertEqual(len(offers),1)
                q=offers[0]
                self.assertEqual((q['material_target_kind'],q['source_operation'],q['receiving_operation']),
                                 ('SYMBOLIC_PARTICIPATION','EAT','REST'))
                if recursive_mode=='decline':return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'form':{'id':'symbolic-rest','kind':'TENSION','content':'Rest can be part of attending to myself.',
                            'cues':['performed_rest'],'scope':{'locations':['home']},'enables':['REST'],
                            'tendencies':[{'action':'REST','polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':q['current_sign_refs'],
                        'prior_episode_refs':[q['source_episode_ref']],'source_form_refs':[q['mediator_ref'],q['target_ref']],
                        'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True,
                        'symbolic_participation_basis_ref':'invented' if recursive_mode=='forge' else q['id']}}]}
            if phase.get('participation') in ('second_elect','second_probe'):
                return {'task':task,'candidates':[]}
            if symbolic_mode and phase['speech'] and e.get('status')=='OBSERVED':
                offers=p.get('historically_possible_symbolic_recognitions',[])
                recognition_offers.append(deepcopy(offers))
                if symbolic_mode=='unaddressed':
                    self.assertFalse(offers)
                    return {'task':task,'candidates':[]}
                if nonverbal:
                    self.assertFalse(offers)
                    sign,=[x for x in e['perceived_cues'] if x.get('kind')=='performed_sing'
                        and x.get('source_actor')=='b' and x.get('clock')==t]
                    q={'current_sign_ref':sign['id']};target={'origin_episode_ref':phase['ordinary_origin_episode_ref']}
                elif ordinary_target:
                    self.assertFalse(any(x['form_ref']=='recurrent-tension' for q in offers for x in q['targets']))
                    sign,=[x for x in e['perceived_cues'] if x.get('kind')=='performed_speak'
                        and x.get('source_actor')=='b' and x.get('clock')==t
                        and x.get('lexical_acquisition_route')=='VOLUNTARILY_ADDRESSED_TO_SELF']
                    q={'current_sign_ref':sign['id']};target={'origin_episode_ref':phase['ordinary_origin_episode_ref']}
                else:
                    self.assertTrue(offers)
                    q=offers[0];target,=[x for x in q['targets'] if x['form_ref']=='recurrent-tension']
                    self.assertEqual(q['received_words'],phase['words'])
                    self.assertTrue(any(x.get('situated_role')=='MEDIATED'
                        for source in target['recurrent_configuration'] for x in source['configuration']))
                if symbolic_mode=='decline' or phase.get('subsequent'):
                    return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'form':{'id':'articulation','kind':'MEDIATOR',
                            'content':'I can make room for unhurried activity.' if nonverbal else 'Quiet can be mine without being a reward.',
                            'cues':['performed_sing'] if nonverbal else ['speech'],'scope':{'locations':['home','hall'] if generic_shared else ['home']},'enables':[],
                            'access':'articulated'},
                    'source_links':[{'source_form_ref':'recurrent-tension','relation':'COMPETES' if competition else 'RECRUITS',
                                     'direction':'FROM_NEW_FORM'}],
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                         'prior_episode_refs':[target['origin_episode_ref']]+([phase['extra_episode_ref']] if generic_shared else []),
                         'source_form_refs':['recurrent-tension'],'retain_current_receipt_witness':True,
                         **({} if generic_shared else {'symbolic_recognition_basis_ref':'invented' if symbolic_mode=='forge' else q['id']})}}]}
            if phase.get('participation') in ('travel_inspect','travel_move'):
                return {'task':task,'candidates':[]}
            if phase.get('participation')=='revise':
                offers=p.get('historically_possible_reconstitutive_relation_revisions',[])
                q,=[q for q in offers if q['basis']['source_form_ref']=='articulation'
                     and q['basis']['target_form_ref']=='recurrent-tension']
                self.assertIn('SUPPORTS',q['allowed_relations'])
                phase['revision_offer']=deepcopy(q)
                return {'task':task,'candidates':[{'kind':'REVALUE_RELATION',
                    'relation_id':q['basis']['relation_ref'],'new_relation':'SUPPORTS',
                    'reconstitution_basis_ref':q['basis_ref']}]}
            if phase.get('participation')=='receive':
                offers=p.get('historically_possible_symbolic_participations',[])
                phase['participation_offers']=deepcopy(offers)
                if participation_mode=='omit' or cross_mode=='injected':
                    self.assertFalse(offers);return {'task':task,'candidates':[]}
                self.assertEqual(len(offers),1)
                q=offers[0]
                self.assertEqual((q['mediator_ref'],q['target_ref'],q['source_operation'],q['receiving_operation']),
                                 ('articulation','recurrent-tension','REST','CARE' if care_mode else 'EAT'))
                if competition:self.assertEqual(q['edge']['competing_relation'],'COMPETES')
                else:self.assertNotIn('competing_relation',q['edge'])
                prior=[q['source_episode_ref']]
                if cross_mode:
                    self.assertEqual(q['source_location'],'home')
                    self.assertEqual(q['location'],'hall')
                    arrival=q['cross_setting_arrival']
                    self.assertEqual(arrival['selection']['departure_site'],'home')
                    self.assertEqual(arrival['location'],'hall')
                    prior.append(arrival['arrival_receipt']['episode_ref'])
                else:self.assertNotIn('cross_setting_arrival',q)
                if care_mode:
                    self.assertEqual(q['receiving_care']['target'],'nadia')
                    self.assertEqual(q['receiving_care']['project_ref'],'particular-care')
                    self.assertIn(q['receiving_care']['presence_ref'],q['current_sign_refs'])
                    if participation_mode=='decline':return {'task':task,'candidates':[]}
                    return {'task':task,'candidates':[{'kind':'ADD_FORM',
                        'form':{'id':'symbolic-care','kind':'TENSION','content':'Care for Nadia and my own quiet need not be enemies.',
                            'cues':['nadia'],'scope':{'locations':['home'],'counterpart':'nadia' if care_mode!='forge_counterpart' else 'b'},
                            'enables':[],'tendencies':[{'action':'CARE','polarity':'APPROACH'}]},
                        'formation_basis':{'experience_ref':e['ref'],'cue_refs':q['current_sign_refs'],
                            'prior_episode_refs':prior,'source_form_refs':[q['mediator_ref'],q['target_ref']],
                            'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True,
                            'symbolic_participation_basis_ref':'invented' if participation_mode=='forge' else q['id']}}]}
                if participation_mode=='decline':return {'task':task,'candidates':[]}
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'form':{'id':'symbolic-meal','kind':'TENSION',
                            'content':'Feeding myself need not be a reward for usefulness.',
                            'cues':['performed_eat'],'scope':{'locations':['hall' if cross_mode else 'home']},
                            'enables':['EAT'] if participation_mode!='forge_means' else ['EAT','REST'],
                            'tendencies':[{'action':'EAT','polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':q['current_sign_refs'],
                         'prior_episode_refs':prior if cross_mode!='omit_arrival' else prior[:1],
                         'source_form_refs':[q['mediator_ref'],q['target_ref']],
                         'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True,
                         'symbolic_participation_basis_ref':'invented' if participation_mode=='forge' else q['id']}}]}
            packets.append(e)
            rows=p.get('historical_psychodynamic_context',{}).get('qualified_local_recurrence_hypotheses',[])
            cs=[]
            if t<=2:
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_rest' and c['source_actor']=='a')
                cs=[{'kind':'ADD_FORM','form':{'id':'f'+str(t),'kind':'TENSION',
                    'content':'Quiet is mine' if t==1 else 'Quiet is an obligation',
                    'cues':['performed_rest'],'enables':['REST'],'strength':.05,'scope':{'locations':['home']},
                    'tendencies':[{'action':'REST','polarity':'APPROACH' if t==1 else 'WITHHOLD'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                    'prior_episode_refs':[],'source_form_refs':[]}}]
            if t==12:
                self.assertEqual(len(rows),1);self.assertEqual(rows[0]['sampled_prior_support_count'],9)
                self.assertTrue(rows[0]['current_matches'])
                if polarity:
                    q=p['historically_possible_coactivation_motifs'][0]
                    cs=[{'kind':'ACQUIRE_RELATIONAL_MOTIF','coactivation_basis_ref':q['id'],
                        'motif':{'source_forms':['f1','f2'],'locations':['home'],'cue_terms':[],
                        'effects':[{'kind':'RELATION_MEDIATION','source':'f1','target':'f2',
                        'relation':'SUPPORTS' if polarity=='APPROACH' else 'CONFLICTS_WITH',
                        'mediated_action':'REST','polarity':polarity}]}}]
            if t==25 and form_mode:
                q,=[q for q in p.get('historically_possible_recurrent_formations',[])]
                formation_offers.append(deepcopy(q))
                if form_mode!='decline':
                    cs=[{'kind':'ADD_FORM','form':{'id':'recurrent-tension','kind':'TENSION',
                         'content':'Quiet is something I can no longer take for granted.',
                         'cues':['performed_rest'],'enables':['REST'],'scope':{'locations':['home']},
                         'tendencies':[{'action':'REST','polarity':'WITHHOLD'}]},
                         'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                          'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[],
                          **({'retain_current_receipt_witness':True,'retain_named_prior_episode_witnesses':True}
                             if ordinary_target else {'recurrent_configuration_basis_ref':'invented' if form_mode=='forge' else q['id']}),
                          **({'recurrent_recruitment_mode':'INHABITED_RECEIVED_COMPANY_FIELD' if inhabited=='admit' else 'invented'} if inhabited else {})}}]
            return {'task':task,'candidates':cs}
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                a=adult('a','A');a['body'].update(rest=.99,nutrition=.99,comfort=.99)
                peers=[]
                if inhabited:peers=[adult('visitor','Visitor','workshop')]
                if symbolic_mode:
                    b=adult('b','B')
                    b['forms']['ordinary-speech']={'id':'ordinary-speech','actor':'b',
                        'kind':'PRACTICE','content':'Fictional incumbent singing practice' if nonverbal else 'Fictional incumbent speaking practice',
                        'enables':['SING'] if nonverbal else ['SPEAK'],'origin':['sourcefree-fictional-adult-fixture'],
                        'cues':[],'always_recruitable':True,'scope':{'locations':['home']},
                        'access':'tacit','lifecycle':'ACTIVE','strength':.5}
                    peers=[b]
                if care_mode:
                    from um_sorok_organism.types import newborn
                    a['projects']=[{'id':'particular-care','object':'Attend to Nadia','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]
                    n=newborn('nadia','Nadia');n['body']['comfort']=.1;peers.append(n)
                w=blank_world()
                if generic_shared:w['sites']['hall']['access']='public'
                if recursive_mode:w['holdings']={'a':{'food':20}}
                if cross_mode:
                    w['sites']['hall']['access']='public'
                    w['sites']['hall']['food']=20
                    w['holdings']={'a':{'food':20}}
                    w['public_notices']=[{'id':'public-hall-direction','location':'home',
                        'public':True,'effective_from':0,'public_terms':['destination:hall'],
                        'public_text':'The hall is a named destination.'}]
                r.ledger.initialize(w,[a,*peers])
                if symbolic_mode:
                    r.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY',
                        'source_ref':'fictional-symbolic-court','paths':[
                        {'observer':x,'source_actor':y,'location':'home','from_clock':0,'through_clock':150,
                         'hearing':True,'sound_path':'audible','visual':True,'light':'lit',
                         'sightline':'unobstructed','facing':'source'} for x,y in [('a','b'),('b','a')]]})
                for i in range(25):
                    if i==24 and form_mode=='forge':
                        from um_sorok_organism.development import InvalidDevelopment
                        before=r.ledger.actor('a');world=r.ledger.world()
                        with self.assertRaisesRegex(InvalidDevelopment,'UNQUALIFIED_RECURRENT_CONFIGURATION_SOURCE'):
                            r.step('a')
                        self.assertEqual(r.ledger.actor('a'),before);self.assertEqual(r.ledger.world(),world)
                        return
                    q=r.step('a');self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
                    a=r.ledger.actor('a')[1];w=r.ledger.world()[1];p=a['evidence_paths'][-1]
                    rr=situated_recurrence_context(a,packets[-1],p['event'])
                    counts.append([x['sampled_prior_support_count'] for x in rr])
                    history.append(deepcopy(rr))
                self.assertEqual(len(a['forms']),2+int(form_mode=='admit'));self.assertEqual(len(a['relational_motifs']),int(bool(polarity)))
                s=compose(materialize(a,w),actor_access(a,w));currents=s.currents
                direct={(x['form_ref'],x['polarity']) for x in currents if x['kind']=='ACQUIRED_ACTION_CURRENT'}
                expected={('f1','APPROACH'),('f2','WITHHOLD')}
                if form_mode=='admit':expected.add(('recurrent-tension','WITHHOLD'))
                self.assertEqual(direct,expected)
                mediation=[x['polarity'] for x in currents if x['kind']=='RELATIONALLY_MEDIATED_ACTION_CURRENT']
                self.assertEqual(mediation,[polarity] if polarity else [])
                self.assertEqual(counts[11:14],[[9],[10],[10]] if polarity else [[9],[10],[11]])
                if polarity:
                    self.assertFalse(history[12][0]['current_matches'])
                    current=history[12][0]['current_receipt']
                    mediated=[q for source in current['sources'] for q in source['configuration']
                              if q.get('situated_role')=='MEDIATED']
                    self.assertEqual(len(mediated),1)
                    self.assertEqual(mediated[0]['effect']['polarity'],polarity)
                    self.assertIsNone(mediated[0]['motif_effect_revision_ref'])
                    recurrent=[q for q in history[-1] if q['current_matches']]
                    self.assertEqual(len(recurrent),1)
                    self.assertGreaterEqual(recurrent[0]['sampled_prior_support_count'],3)
                    # Cut only the acquired relation; leave actual operations
                    # and directly acquired forms in place. No false collapse
                    # of a formerly mediated receipt into a direct recurrence.
                    cut=deepcopy(a);cut['relational_motifs']=[]
                    self.assertEqual(situated_recurrence_context(cut,packets[-1],p['event']),[])
                    # Same refs, receipts and operations, different acquired
                    # semantic content is not the same historical power.
                    from um_sorok_organism.relational_metabolism import project_coactivation_motif
                    cut=deepcopy(a);cut['forms']['f1']['content']='A different acquired meaning'
                    self.assertEqual(cut['forms']['f1']['historical_formation'],a['forms']['f1']['historical_formation'])
                    self.assertIsNone(project_coactivation_motif(cut,cut['relational_motifs'][0]))
                    self.assertEqual(situated_recurrence_context(cut,packets[-1],p['event']),[])
                    # The native owner permits contextual scope changes; do
                    # not confuse later availability with historical identity.
                    cut=deepcopy(a);cut['forms']['f1']['scope']={'locations':['elsewhere']}
                    self.assertIsNotNone(project_coactivation_motif(cut,cut['relational_motifs'][0]))
                    self.assertEqual(situated_recurrence_context(cut,packets[-1],p['event']),history[-1])
                    cut=deepcopy(a);path=cut['evidence_paths'][-1]
                    receipt=path['situated_coactivation_analytic_only']
                    receipt['operative_mediations'][0]['polarity']='WITHHOLD' if polarity=='APPROACH' else 'APPROACH'
                    from um_sorok_organism.types import stable_id
                    receipt['id']=stable_id('situated_coactivation',{k:v for k,v in receipt.items() if k!='id'})
                    self.assertEqual(situated_recurrence_context(cut,packets[-1],p['event']),[])
                else:self.assertTrue(history[-1][0]['current_matches'])
                if form_mode:
                    from um_sorok_organism.historical_formation import historical_form_standing
                    self.assertEqual(len(formation_offers),1)
                    if form_mode=='admit':
                        f=a['forms']['recurrent-tension'];formation=f['historical_formation']
                        if ordinary_target:
                            self.assertNotIn('recurrent_configuration_basis',formation)
                            self.assertEqual(formation['explicit_current_receipt_witness']['kind'],'LIVED_EPISODE')
                            phase['ordinary_origin_episode_ref']=formation['explicit_current_receipt_witness']['witness']['episode_ref']
                            origin_event=formation['event']
                        else:
                            basis=formation['recurrent_configuration_basis']
                            self.assertEqual(basis,formation_offers[0]);origin_event=basis['prior_event_refs'][0]
                        self.assertTrue(historical_form_standing(a,f))
                        cut=deepcopy(a);cut['evidence_paths']=[q for q in cut['evidence_paths'] if q.get('event')!=origin_event]
                        self.assertFalse(historical_form_standing(cut,f))
                        self.assertTrue(historical_form_standing(cut,cut['forms']['f1']))
                    later=r.step('a')
                    self.assertEqual((later['attempt'],later['status']),('WAIT' if form_mode=='admit' else 'REST','PERFORMED'))
                    if form_mode=='admit':
                        again=r.ledger.actor('a')[1]
                        self.assertTrue(historical_form_standing(again,again['forms']['recurrent-tension']))
                if inhabited=='admit':
                    for _ in range(8):r.step('a',requested_action='WAIT')
                    a=r.ledger.actor('a')[1];world=r.ledger.world()[1]
                    f=a['forms']['recurrent-tension'];ctx=f['historical_formation']['recurrent_recruitment_context']
                    self.assertEqual(ctx['company_fields'],[[]])
                    self.assertFalse(any(q.get('kind')=='performed_rest' for q in actor_access(a,world).cues))
                    self.assertIn(f['id'],{q['id'] for q in compose(materialize(a,world),actor_access(a,world)).recruited})
                    cut=deepcopy(a);cut['forms'][f['id']]['historical_formation']['recurrent_recruitment_context']['company_fields']=[['visitor']]
                    self.assertFalse(historical_form_standing(cut,cut['forms'][f['id']]))
                    self.assertEqual(r.step('visitor',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    a=r.ledger.actor('a')[1];world=r.ledger.world()[1]
                    self.assertNotIn(f['id'],{q['id'] for q in compose(materialize(a,world),actor_access(a,world)).recruited})
                    self.assertEqual(r.step('visitor',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    a=r.ledger.actor('a')[1];world=r.ledger.world()[1]
                    self.assertIn(f['id'],{q['id'] for q in compose(materialize(a,world),actor_access(a,world)).recruited})
                    r.close();r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                    phase['participation']='inhabited_elect'
                    q=r.step('a');self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
                    a=r.ledger.actor('a')[1]
                    self.assertEqual(a['evidence_paths'][-1]['pre_world_operative_policy_witness_analytic_only']['historical_form_exercise']['source_form_ref'],f['id'])
                if symbolic_mode:
                    if generic_shared:
                        # A genuinely lived second setting qualifies the native
                        # general formation scope; no installed portability.
                        self.assertEqual(r.step('a',requested_action='MOVE',object_ref='hall')['status'],'PERFORMED')
                        self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
                        aa=r.ledger.actor('a')[1];ep=aa['lived_genesis_episodes'][-1]
                        self.assertEqual(ep['location'],'hall');phase['extra_episode_ref']=ep['id']
                        self.assertEqual(r.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    # Earlier rest signs must expire, so the old form is
                    # dormant in the reached set, not deleted or lifecycle-ended.
                    for _ in range(8):r.step('a',requested_action='WAIT')
                    a=r.ledger.actor('a')[1];world=r.ledger.world()[1]
                    self.assertNotIn('recurrent-tension',{q['id'] for q in compose(materialize(a,world),actor_access(a,world)).recruited})
                    phase['speech']=True
                    if symbolic_mode=='forge':
                        from um_sorok_organism.development import InvalidDevelopment
                        before=r.ledger.actor('a');world=r.ledger.world()
                        with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_SYMBOLIC_RECOGNITION'):
                            r.step('b')
                        self.assertEqual(r.ledger.actor('a'),before);self.assertEqual(r.ledger.world(),world)
                        return
                    self.assertEqual(r.step('b')['status'],'PERFORMED')
                    phase['speech']=False
                    a=r.ledger.actor('a')[1];world=r.ledger.world()[1]
                    self.assertEqual('articulation' in a['forms'],symbolic_mode=='admit')
                    situated=compose(materialize(a,world),actor_access(a,world))
                    self.assertEqual('recurrent-tension' in {q['id'] for q in situated.recruited},symbolic_mode=='admit' and not competition)
                    if symbolic_mode=='admit':
                        f=a['forms']['articulation'];formation=f['historical_formation']
                        basis=formation.get('symbolic_recognition_basis',{'event_ref':formation['event'],'received_words':phase['words']})
                        self.assertTrue(historical_form_standing(a,f))
                        if generic_shared:
                            self.assertNotIn('symbolic_recognition_basis',formation)
                            self.assertEqual(f['scope'],{'locations':['home','hall']})
                        cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=basis['event_ref']]
                        self.assertFalse(historical_form_standing(cut,f))
                        self.assertTrue(historical_form_standing(cut,cut['forms']['recurrent-tension']))
                        cut=deepcopy(a);cut['forms']['recurrent-tension']['content']='Altered meaning'
                        if not generic_shared:self.assertFalse(historical_form_standing(cut,f))
                        for _ in range(8):r.step('a',requested_action='WAIT')
                        phase.update(speech=True,subsequent=True,words='The weather is ordinary.')
                        self.assertEqual(r.step('b')['status'],'PERFORMED')
                        a=r.ledger.actor('a')[1];world=r.ledger.world()[1]
                        reached={q['id'] for q in compose(materialize(a,world),actor_access(a,world)).recruited}
                        if generic_shared:self.assertIn('articulation',reached)
                        else:self.assertNotIn('articulation',reached)
                        if competition:
                            # Supply the target's independent sensory route.
                            # This injected priming act is not the later
                            # independently elected source exercise.
                            x=r.step('a',requested_action='REST')
                            self.assertEqual((x['attempt'],x['status']),('REST','PERFORMED'))
                        phase['words']=basis['received_words']
                        self.assertEqual(r.step('b')['status'],'PERFORMED')
                        a=r.ledger.actor('a')[1];world=r.ledger.world()[1]
                        situated=compose(materialize(a,world),actor_access(a,world))
                        self.assertIn('recurrent-tension',{q['id'] for q in situated.recruited})
                        if competition:
                            self.assertIn({'a':'articulation','b':'recurrent-tension','reason':'ADMITTED_COMPETITION'},
                                          situated.disagreements)
                        if participation_mode:
                            if revised:
                                phase.update(speech=False,participation='revise')
                                self.assertEqual(r.step('a')['status'],'PERFORMED')
                                aa=r.ledger.actor('a')[1]
                                edge=next(l for l in aa['links'] if l['source']=='articulation' and l['target']=='recurrent-tension')
                                if generic_shared:
                                    self.assertEqual(edge['relation'],'RECRUITS')
                                    rev=edge['contextual_revaluations'][-1]
                                    self.assertEqual((rev['location'],rev['new_relation']),('home','SUPPORTS'))
                                else:
                                    self.assertEqual(edge['relation'],'SUPPORTS');rev=edge['relational_history'][-1]
                                phase['revision']=deepcopy(rev)
                                phase.update(speech=True,participation=None)
                                self.assertEqual(r.step('b')['status'],'PERFORMED')
                            phase.update(speech=False,participation='elect')
                            q=r.step('a');self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
                            aa=r.ledger.actor('a')[1];source=aa['evidence_paths'][-1]
                            self.assertTrue(source['symbolic_course_edges_analytic_only'])
                            if cross_mode:
                                phase['participation']='travel_inspect'
                                if cross_mode!='injected':
                                    x=r.step('a');self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                                phase['participation']='travel_move'
                                x=r.step('a',requested_action='MOVE',object_ref='hall') if cross_mode=='injected' else r.step('a')
                                self.assertEqual((x['attempt'],x['status']),('MOVE','PERFORMED'))
                                self.assertEqual(r.ledger.world()[1]['positions']['a'],'hall')
                            phase['participation']='receive'
                            if participation_mode in ('forge','forge_means') or cross_mode=='omit_arrival' or care_mode=='forge_counterpart':
                                from um_sorok_organism.development import InvalidDevelopment
                                before=r.ledger.actor('a');world=r.ledger.world()
                                with self.assertRaises(InvalidDevelopment):r.step('a')
                                self.assertEqual(r.ledger.actor('a'),before);self.assertEqual(r.ledger.world(),world)
                                return
                            q=r.step('a');self.assertEqual((q['attempt'],q['status']),('CARE' if care_mode else 'EAT','PERFORMED'))
                            a=r.ledger.actor('a')[1];world=r.ledger.world()[1]
                            if care_mode:
                                from um_sorok_organism.historical_formation import world_qualified_formation_view
                                self.assertEqual('symbolic-care' in a['forms'],participation_mode=='admit')
                                self.assertEqual(world['public_history'][-1]['target'],'nadia')
                                if participation_mode=='admit':
                                    z=a['forms']['symbolic-care'];zb=z['historical_formation']['symbolic_participation_basis']
                                    self.assertTrue(historical_form_standing(world_qualified_formation_view(world,a),z))
                                    self.assertIn('symbolic-care',{q['id'] for q in compose(materialize(a,world),actor_access(a,world)).recruited})
                                    cut=deepcopy(world);cut['positions']['nadia']='hall'
                                    self.assertNotIn('symbolic-care',{q['id'] for q in compose(materialize(a,cut),actor_access(a,cut)).recruited})
                                    cut=deepcopy(a);cut['care_contribution_episodes']=[]
                                    self.assertFalse(historical_form_standing(cut,z))
                                    cut=deepcopy(world)
                                    next(q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')==zb['receiving_care']['own_sign_ref'])['target']='b'
                                    self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),z))
                                    self.assertTrue(historical_form_standing(a,a['forms']['articulation']))
                                self.assertTrue(r.verify()['valid']);return
                            formed=participation_mode=='admit' and cross_mode!='injected'
                            self.assertEqual('symbolic-meal' in a['forms'],formed)
                            if formed:
                                f=a['forms']['symbolic-meal'];b=f['historical_formation']['symbolic_participation_basis']
                                self.assertTrue(historical_form_standing(a,f))
                                if generic_shared:
                                    self.assertEqual(b['historical_mediation_source']['kind'],
                                        'RECEIVED_NONVERBAL_RECONSTITUTION' if nonverbal else 'RECEIVED_ADDRESS_RECONSTITUTION')
                                    self.assertEqual(b['edge']['operative_context_scope'],['home','hall'])
                                    from um_sorok_organism.historical_formation import world_qualified_formation_view
                                    self.assertTrue(historical_form_standing(world_qualified_formation_view(world,a),f))
                                    if ordinary_target:
                                        origin=b['ordinary_lived_target_origin']
                                        self.assertEqual(origin['episode_ref'],phase['ordinary_origin_episode_ref'])
                                        self.assertNotIn('material_target_kind',b)
                                        for source_sign in (origin['own_sign_ref'],b['historical_mediation_source']['received_sign_ref']):
                                            severed=deepcopy(world);severed['public_history']=[q for q in severed['public_history']
                                                if q.get('primary_occurrence_cue_ref')!=source_sign]
                                            self.assertFalse(historical_form_standing(world_qualified_formation_view(severed,a),f))
                                            self.assertNotIn('symbolic-meal',{q['id'] for q in compose(
                                                materialize(a,severed),actor_access(a,severed)).recruited})
                                    cut=deepcopy(a);source=b['historical_mediation_source']
                                    old=next(p for p in cut['evidence_paths'] if p['event']==source['event_ref'])
                                    if nonverbal:old.pop('received_event_source_analytic_only',None)
                                    else:old['addressed_self_expression_analytic_only']=[]
                                    self.assertFalse(historical_form_standing(cut,f))
                                if revised:
                                    rev=phase['revision'];row=b['edge']
                                    if generic_shared:
                                        self.assertEqual(row['operative_context_revision_ref'],rev['id'])
                                        rev_event=rev['event_ref']
                                        self.assertEqual(row['operative_context_revision_event_ref'],rev_event)
                                    else:
                                        self.assertEqual(row['operative_revision_ref'],rev['reconstitutive_revision']['id'])
                                        rev_event=rev['event'];self.assertEqual(row['operative_revision_event_ref'],rev_event)
                                    cut=deepcopy(a)
                                    cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=rev_event]
                                    self.assertFalse(historical_form_standing(cut,f))
                                    self.assertTrue(historical_form_standing(cut,cut['forms']['articulation']))
                                    cut=deepcopy(a);edge=next(l for l in cut['links'] if l['id']==row['edge_ref'])
                                    edge['relational_history']=[];edge['relation']='RECRUITS';edge.pop('contextual_revaluations',None)
                                    self.assertFalse(historical_form_standing(cut,f))
                                if cross_mode:
                                    from um_sorok_organism.historical_formation import world_qualified_formation_view
                                    from um_sorok_organism.slow_recurrence import qualified_material_symbolic_participation_refs
                                    self.assertTrue(historical_form_standing(world_qualified_formation_view(world,a),f))
                                    self.assertIn(b['id'],qualified_material_symbolic_participation_refs(world,a))
                                    arrival=b['cross_setting_arrival']['arrival_receipt']
                                    cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=arrival['event_ref']]
                                    self.assertFalse(historical_form_standing(cut,f))
                                    self.assertTrue(historical_form_standing(cut,cut['forms']['articulation']))
                                    severed=deepcopy(world);severed['public_history']=[q for q in severed['public_history']
                                        if q.get('own_arrival_cue_ref')!=arrival['perceived_cue_ref']]
                                    view=world_qualified_formation_view(severed,a)
                                    self.assertFalse(historical_form_standing(view,f))
                                    self.assertTrue(historical_form_standing(view,a['forms']['articulation']))
                                    self.assertNotIn('symbolic-meal',{q['id'] for q in compose(
                                        materialize(a,severed),actor_access(a,severed)).recruited})
                                    self.assertNotIn('articulation',{q['id'] for q in compose(
                                        materialize(a,world),actor_access(a,world)).recruited})
                                for field in ('symbolic_course_edges_analytic_only','pre_world_operative_policy_witness_analytic_only'):
                                    cut=deepcopy(a)
                                    next(p for p in cut['evidence_paths'] if p['event']==b['source_event_ref']).pop(field)
                                    self.assertFalse(historical_form_standing(cut,f))
                                    self.assertTrue(historical_form_standing(cut,cut['forms']['articulation']))
                                cut=deepcopy(a);cut['links']=[l for l in cut['links'] if l['id']!=b['edge']['edge_ref']]
                                self.assertFalse(historical_form_standing(cut,f))
                                cut=deepcopy(a);cut['forms']['symbolic-meal']['enables'].append('REST')
                                self.assertFalse(historical_form_standing(cut,cut['forms']['symbolic-meal']))
                                r.close()
                                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                                self.assertTrue(historical_form_standing(r.ledger.actor('a')[1],f))
                                phase['participation']='probe'
                                q=r.step('a');self.assertEqual((q['attempt'],q['status']),('EAT','PERFORMED'))
                                if recursive_mode:
                                    from um_sorok_organism.historical_formation import world_qualified_formation_view
                                    phase.update(speech=True,second_address=True,words='Attending to yourself does not require a reward.')
                                    q=r.step('b');self.assertEqual((q['attempt'],q['status']),('SPEAK','PERFORMED'))
                                    a=r.ledger.actor('a')[1]
                                    self.assertTrue(historical_form_standing(a,a['forms']['meal-articulation']))
                                    phase.update(speech=False,second_address=False,participation='second_elect')
                                    q=r.step('a');self.assertEqual((q['attempt'],q['status']),('EAT','PERFORMED'))
                                    phase['participation']='second_receive'
                                    if recursive_mode=='forge':
                                        from um_sorok_organism.development import InvalidDevelopment
                                        before=r.ledger.actor('a');ww=r.ledger.world()
                                        with self.assertRaises(InvalidDevelopment):r.step('a')
                                        self.assertEqual(r.ledger.actor('a'),before);self.assertEqual(r.ledger.world(),ww)
                                        return
                                    q=r.step('a');self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
                                    a=r.ledger.actor('a')[1];ww=r.ledger.world()[1]
                                    self.assertEqual('symbolic-rest' in a['forms'],recursive_mode=='admit')
                                    if recursive_mode=='admit':
                                        z=a['forms']['symbolic-rest'];zb=z['historical_formation']['symbolic_participation_basis']
                                        self.assertTrue(historical_form_standing(world_qualified_formation_view(ww,a),z))
                                        cut=deepcopy(a)
                                        next(p for p in cut['evidence_paths'] if p['event']==b['source_event_ref']).pop('symbolic_course_edges_analytic_only')
                                        self.assertFalse(historical_form_standing(cut,z))
                                        self.assertFalse(historical_form_standing(cut,cut['forms']['symbolic-meal']))
                                        self.assertTrue(historical_form_standing(cut,cut['forms']['recurrent-tension']))
                                        cut=deepcopy(ww)
                                        cut['public_history']=[q for q in cut['public_history']
                                            if q.get('primary_occurrence_cue_ref')!=zb['current_sign_refs'][0]]
                                        v=world_qualified_formation_view(cut,a)
                                        self.assertFalse(historical_form_standing(v,z))
                                        self.assertTrue(historical_form_standing(v,a['forms']['symbolic-meal']))
                                        r.close()
                                        r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                                        phase['participation']='second_probe'
                                        q=r.step('a');self.assertEqual((q['attempt'],q['status']),('REST','PERFORMED'))
                self.assertTrue(r.verify()['valid'])
                print(polarity or 'NULL', 'support',counts[11:],'mediation',mediation)
                return w,a['body'],history[-1]
            finally:r.close()
    def test_repetition_and_optional_opposed_interconstitution(self):
        a=self.arm(None);b=self.arm('APPROACH');c=self.arm('WITHHOLD')
        self.assertEqual(a[:2],b[:2]);self.assertEqual(b[:2],c[:2])
        self.assertNotEqual(b[2],c[2])

    def test_repetition_may_constitute_new_meaning_or_not(self):
        for mode in ('admit','decline','forge'):
            with self.subTest(mode=mode):self.arm('APPROACH',mode)

    def test_symbolic_recognition_optional_and_exact_later_solicitation(self):
        for mode in ('admit','decline','forge','unaddressed'):
            with self.subTest(mode=mode):self.arm('APPROACH','admit',symbolic_mode=mode)

    def test_symbolic_articulation_becomes_material_participation_ingredient(self):
        for mode in ('admit','decline','omit','forge','forge_means'):
            with self.subTest(mode=mode):self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode)

    def test_symbolic_participation_after_actual_independently_elected_arrival(self):
        for mode,travel in (('admit','elected'),('decline','elected'),('omit','elected'),
                            ('admit','injected'),('admit','omit_arrival'),('forge','elected')):
            with self.subTest(mode=mode,travel=travel):
                self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode,cross_mode=travel)

    def test_inhabited_recurrence_recruits_after_original_sign_expiry_only_in_received_company(self):
        self.arm('APPROACH','admit',inhabited='admit')

    def test_symbolic_participation_in_independently_selected_particular_costly_care(self):
        for mode,care in (('admit','particular'),('decline','particular'),('omit','particular'),
                          ('forge','particular'),('admit','forge_counterpart')):
            with self.subTest(mode=mode,care=care):
                self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode,care_mode=care)

    def test_actual_competing_symbolic_powers_can_participate_without_resolution(self):
        for mode in ('admit','decline','omit','forge'):
            with self.subTest(mode=mode):
                self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode,competition=True)

    def test_revalued_symbolic_relation_becomes_later_participation_ingredient(self):
        self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode='admit',revised=True)

    def test_generic_received_address_shared_relation_into_later_participation(self):
        for mode in ('admit','decline','omit'):
            with self.subTest(mode=mode):
                self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode,revised=True,generic_shared=True)

    def test_ordinary_lived_target_through_shared_mediation_into_further_life(self):
        for mode in ('admit','decline','omit'):
            with self.subTest(mode=mode):
                self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode,
                         revised=True,generic_shared=True,ordinary_target=True)

    def test_ordinary_lived_target_through_received_nonverbal_activity(self):
        for mode in ('admit','decline','omit'):
            with self.subTest(mode=mode):
                self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode=mode,
                         revised=True,generic_shared=True,ordinary_target=True,nonverbal=True)

    def test_symbolically_constituted_power_becomes_later_symbolic_ingredient(self):
        for mode in ('admit','decline','omit','forge'):
            with self.subTest(mode=mode):
                self.arm('APPROACH','admit',symbolic_mode='admit',participation_mode='admit',recursive_mode=mode)

if __name__=='__main__':unittest.main()
