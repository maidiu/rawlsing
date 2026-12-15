"""Actual exercised concern on one object -> distinct own play -> optional new meaning."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h162_material_play import play_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history,occasion_terms,next_boundary
from um_sorok_organism.material_investments import material_investment_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection,expand_development_decisions

class CrossObjectPlayMeaning(unittest.TestCase):
    def arm(self,db,mode,*,exact_material=False):
        reflect=mode.startswith('reflect_');formed=mode=='accept' or reflect
        mediate=mode.startswith('reflect_mediate')
        recursive=mode.startswith('reflect_mediate_recursive')
        selected=recursive and mode!='reflect_mediate_recursive_unselected'
        joint=mode.startswith('reflect_mediate_recursive_joint')
        s={'stage':'read','offers':[],'options':[],'cross':[],'affect':[],'expressions':0}
        def policy(task,p):
            stage=s['stage']
            if task=='expression':
                if p.get('expression_phase')=='PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT':
                    s['expressions']+=1
                    self.assertEqual(set(p['actor_accessible']['selected_remembered_contents']),{'The first tile was turning beneath my hand.','The second tile felt quite different.'})
                    return {'task':task,'private_self_language':'I can be drawn to one surface and recoil from another.'}
                return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if stage=='joint_origin':return {'task':task,'action':'ORIENT'}
                if stage=='joint_exercise':
                    choices=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                             if q['source_form_ref']=='independent-attention' and o['operation']=='ORIENT']
                    self.assertEqual(len(choices),1);o,q=choices[0]
                    result={'task':task,'practical_option_id':o['option_id']}
                    if mode!='reflect_mediate_recursive_joint_unexercised':result['historical_form_exercise_ref']=q['id']
                    return result
                if stage=='recursive_rest':return {'task':task,'action':'REST'}
                if stage=='recursive_rest_probe':
                    if joint:
                        choices=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[])
                                 if q['source_form_ref']=='new-affect-rest' and o['operation']=='REST']
                        if choices:
                            self.assertEqual(len(choices),1);o,q=choices[0]
                            return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                    return {'task':task,'action':'REST' if any('new-affect-rest' in o.get('basis',[]) for o in p['options'] if o['action']=='REST') else 'WAIT'}
                if stage=='joint_further':return {'task':task,'action':'ORIENT'}
                if stage=='reflect':
                    rows=p.get('private_comparison_options',[])
                    a=[q for q in rows if q.get('material_investment_object',{}).get('investment_ref')==s['parent']]
                    b=[q for q in rows if q.get('material_investment_object',{}).get('investment_ref')==s['child']]
                    self.assertEqual((len(a),len(b)),(1,1))
                    response={'task':task,'selection':{'roster':'private_comparison_options','index':rows.index(a[0]),'companion_index':rows.index(b[0])}}
                    if mode=='reflect_legacy':response['private_rehearsal_content']='Legacy hypothesis.'
                    else:response['private_rehearsal_realization']='ACTOR_LIMITED_SELF_LANGUAGE'
                    return expand_actor_attempt_selection(p,response)
                if stage=='trial':
                    rows=[q for q in p.get('possible_end_trials',[]) if q.get('selected_occasion_terms',{}).get('activity_object_ref')=='tile']
                    if rows:return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                op='INSPECT' if stage in ('read','read_second','read_third') else 'TURN_OBJECT'
                rows=[q for q in p.get('practical_options',[]) if q.get('operation')==op
                      and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION']
                if stage in ('read','own','later','exercise','read_second','receive','probe','mediate','recursive_exercise','read_third','receive_third') and rows:
                    if stage in ('read_second','receive','probe','mediate','recursive_exercise'):
                        rows=[q for q in rows if q.get('occasion_notice_ref')=='second-poster']
                    if stage in ('read_third','receive_third'):
                        rows=[q for q in rows if q.get('occasion_notice_ref')=='third-poster']
                    if not rows:return {'task':task,'action':'WAIT'}
                    s['options'].extend(rows)
                    result={'task':task,'practical_option_id':rows[0]['option_id']}
                    if stage=='exercise' and mode!='no_election':
                        choices=[q for q in rows[0].get('material_exercise_choices',[]) if q['orientation']=='SUSTAIN']
                        self.assertEqual(len(choices),1)
                        result['material_exercise_investment_ref']=choices[0]['investment_ref']
                    if stage=='recursive_exercise' and selected:
                        choices=[q for q in rows[0].get('material_exercise_choices',[]) if q['investment_ref']==s['affect_parent']]
                        self.assertEqual(len(choices),1)
                        result['material_exercise_investment_ref']=choices[0]['investment_ref']
                    return result
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if stage=='reflect':
                    rows=p.get('historically_possible_lived_affects',[])
                    q=[(i,b) for i,b in enumerate(rows) if b.get('material_affect_scope',{}).get('cross_object_ancestry')]
                    s['affect']=deepcopy(q)
                    if mode=='reflect_legacy':
                        self.assertFalse(q);return {'task':task,'candidates':[]}
                    self.assertEqual(len(q),1)
                    if mode=='reflect_decline':return {'task':task,'candidates':[]}
                    c=expand_development_decisions(p,{'task':task,'decisions':[{'offer':'historically_possible_lived_affects','index':q[0][0],'construct':'LIVED_FORM_AFFECT','augment':{'affect_name':'unease','personal_sense':'The contrast matters in its own right.','course_orientation':'WITHHOLD'}}]})['candidates'][0]
                    if mode=='reflect_forge':c['basis']['material_affect_scope']['material_object_ref']='tile'
                    return {'task':task,'candidates':[c]}
                if stage=='mediate':
                    offers=p.get('historically_possible_affect_play_meanings',[])
                    self.assertEqual(len(offers),1)
                    s['mediation']=deepcopy(offers[0])
                    if mode=='reflect_mediate_decline':return {'task':task,'candidates':[]}
                    c=expand_development_decisions(p,{'task':task,'decisions':[{
                        'offer':'historically_possible_affect_play_meanings','index':0,'construct':'AFFECT_PLAY_MEANING',
                        'augment':{'orientation':'SUSTAIN','affect_play_meaning':'Even the uneasy surface has become worth exploring.'}}]})['candidates'][0]
                    if mode=='reflect_mediate_forge':c['material_affect_play_basis']['affect_ref']='invented'
                    return {'task':task,'candidates':[c]}
                if stage=='joint_further':
                    rows=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='new-affect-rest']
                    expected=mode=='reflect_mediate_recursive_joint'
                    self.assertEqual(len(rows),int(expected))
                    if not rows:return {'task':task,'candidates':[]}
                    q=rows[0];ingredient=q['historical_ingredient']
                    ancestry=ingredient['acquisition_apprehension_ancestry'];self.assertTrue(ancestry['not_actor_memory_or_complete_ancestry'])
                    material=[r for r in ancestry['sources'] if r['source_kind']=='ACTUALLY_EXERCISED_MATERIAL_CONCERN']
                    self.assertEqual(len(material),1);m=material[0]
                    self.assertEqual(m['source_investment_ref'],s['affect_parent'])
                    self.assertEqual(m['prior_affect_play_meaning'],'Even the uneasy surface has become worth exploring.')
                    self.assertEqual(m['material_surface_as_received'],s['expected_surface'])
                    self.assertEqual(ingredient['acquisition_source_form_refs'],['independent-attention'])
                    self.assertEqual(len(ingredient['acquisition_exercised_use_refs']),1)
                    e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_orient' and c.get('source_actor')=='a')
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'quiet-attentive-return','kind':'PRACTICE',
                        'content':'I can return to a difficult surface with quiet and attention.', 'access':'tacit',
                        'cues':[sign['kind']],'enables':['ORIENT'],'scope':{'locations':[e['location']]}},
                        'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['prior_episode_ref']],
                        'source_form_refs':[q['source_form_ref']],'exercised_form_source_refs':[q['source_form_ref']],
                        'exercised_formation_use_refs':[ingredient['exercise_use_ref']],
                        'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}}]}
                if stage=='joint_origin':
                    e=p['experience'];sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_orient' and c.get('source_actor')=='a')
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{'id':'independent-attention','kind':'PRACTICE',
                        'content':'Attending to what is here without needing to do anything to it.', 'access':'tacit',
                        'cues':[sign['kind']],'enables':['ORIENT'],'scope':{'locations':[e['location']]}},
                        'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]}
                if stage=='recursive_rest':
                    rows=[b for b in p.get('historically_exercised_material_concern_sources',[]) if b['source_investment_ref']==s['affect_parent']]
                    self.assertEqual(len(rows),int(selected))
                    if not rows or mode=='reflect_mediate_recursive_decline':return {'task':task,'candidates':[]}
                    b=rows[0];self.assertEqual(b['receiving_operation'],'REST')
                    self.assertEqual(b['prior_affect_play_meaning'],'Even the uneasy surface has become worth exploring.')
                    extra={};prior=[b['prior_episode_ref']];sources=[]
                    if joint:
                        forms=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='independent-attention']
                        self.assertEqual(len(forms),int(mode!='reflect_mediate_recursive_joint_unexercised'))
                        if not forms or mode=='reflect_mediate_recursive_joint_decline':return {'task':task,'candidates':[]}
                        q=forms[0];prior.append(q['prior_episode_ref']);sources=[q['source_form_ref']]
                        if exact_material:
                            from modern_generation_port_r28 import exercised_power_candidate,exercised_power_meaning_check
                            v={'form':{'id':'new-affect-rest','kind':'PRACTICE','content':'A pause may leave room for the difficult object to be noticed again.',
                                'cues':['performed_rest'],'enables':['REST'],'scope':{'locations':['home']}},
                                'receiving_signs':[{'id':b['current_sign_refs'][0]}],
                                'additional_material_concern_match':{'source_ref':b['id'],'prior_episode_ref':b['prior_episode_ref']}}
                            exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v)
                            c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c)
                            self.assertEqual(set(c['formation_basis']['prior_episode_refs']),set(prior))
                            bad=deepcopy(v);bad['additional_material_concern_match']['source_ref']='invented'
                            self.assertIsNone(exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,bad,p))
                            bad=deepcopy(p);bad['historically_exercised_material_concern_sources']=[]
                            self.assertIsNone(exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,bad))
                            return {'task':task,'candidates':[c]}
                        extra={'exercised_form_source_refs':sources,'exercised_formation_use_refs':[q['historical_ingredient']['exercise_use_ref']],
                            'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True}
                    return {'task':task,'candidates':[{'kind':'ADD_FORM',
                        'form':{'id':'new-affect-rest','kind':'PRACTICE','content':'A pause may leave room for the difficult object to be noticed again.',
                            'cues':['performed_rest'],'enables':['REST'],'scope':{'locations':['home']}},
                        'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[b['current_sign_refs'][0]],
                            'prior_episode_refs':prior,'source_form_refs':sources,'exercised_material_concern_ref':b['id'],**extra}}]}
                if stage in ('recursive_other','receive_third'):
                    family='historically_possible_play_reconstitutions' if stage=='recursive_other' else 'historically_possible_cross_object_play_meanings'
                    key='material_play_reconstitution_basis' if stage=='recursive_other' else 'cross_object_play_basis'
                    obj='second' if stage=='recursive_other' else 'third'
                    rows=[b for q in p.get('historically_possible_material_meanings',[]) for b in q.get(family,[]) if b.get('prior_investment_ref')==s['affect_parent']]
                    s[stage]=deepcopy(rows)
                    self.assertEqual(len(rows),int(selected))
                    if not rows or mode=='reflect_mediate_recursive_decline':return {'task':task,'candidates':[]}
                    c={'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':obj,'orientation':'UNRESOLVED',key:rows[0]}
                    if stage=='receive_third':c['cross_object_play_meaning']='This differently shaped surface invites another way of exploring.'
                    return {'task':task,'candidates':[c]}
                if stage=='form':
                    rows=p.get('historically_possible_material_play_ends',[])
                    if rows:
                        b=rows[-1]
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Explore the changing coloured surface for its own sake.',
                            'possible_means':['TURN_OBJECT'],'cue_terms':[],
                            'perceived_cue_ref':b['perceived_cue_ref'],'origin_material_object_ref':'tile',
                            'material_play_end_basis':b}]}
                if stage=='later':
                    rows=[b for q in p.get('historically_possible_material_meanings',[])
                          for b in q.get('historically_possible_play_trial_investments',[])]
                    s['offers'].extend(rows)
                    if rows:
                        b=deepcopy(rows[-1])
                        cs=[{'kind':'INVEST_MATERIAL_OBJECT',
                            'material_object_ref':'tile','orientation':o,'material_play_investment_basis':b}
                            for o in ('SUSTAIN','WITHHOLD')]
                        if reflect:cs.append({'kind':'MEMORY','content':'The first tile was turning beneath my hand.','cue_terms':['turn_object']})
                        return {'task':task,'candidates':cs}
                if stage=='receive':
                    rows=[b for q in p.get('historically_possible_material_meanings',[])
                          for b in q.get('historically_possible_cross_object_play_meanings',[])]
                    s['cross'].extend(rows)
                    if rows and mode!='decline':
                        b=deepcopy(rows[-1])
                        if mode=='forge':b['source_material_object_ref']='invented'
                        cs=[{'kind':'INVEST_MATERIAL_OBJECT',
                            'material_object_ref':'second','orientation':'WITHHOLD',
                            'cross_object_play_basis':b,
                            'cross_object_play_meaning':'Unlike the familiar tile, this surface feels too unsettled to keep turning.'}]
                        if reflect:cs.append({'kind':'MEMORY','content':'The second tile felt quite different.','cue_terms':['turn_object']})
                        return {'task':task,'candidates':cs}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        def reopen():return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def advance(r,clock):
            s['stage']='wait'
            while (world:=r.ledger.world()[1])['clock']<clock:
                now=world['clock'];days=min(4,clock-now)
                boundary=next_boundary(world,days)
                if boundary is not None:days=min(days,boundary['at']-now)
                self.assertGreater(days,0)
                r.background(days)
            self.assertEqual(r.ledger.world()[1]['clock'],clock)
        r=reopen()
        try:
            w=play_world()
            first=w['ordinary_occasion_charters']['evening'];first['series_occurrences']=4
            w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(first)
            second=deepcopy(w['material_objects']['tile']);second['id']='second'
            second['ordinary_handling']['source_ref']='second-physical'
            second['ordinary_handling']['faces']=[{'hue':'green','contour':'angular','pattern':'plain'},
                                                  {'hue':'yellow','contour':'angular','pattern':'spotted'}]
            w['material_objects']['second']=second
            p=deepcopy(first);p.update(id='second-play',source_ref='second-independent-charter',
                activity_object_ref='second',start=44,end=50,series_occurrences=4 if mediate else 2,public_notice_ref='second-poster')
            p['required_material_context']['object_ref']='second'
            w['ordinary_occasion_charters']['second-play']=p
            w['public_notices'].append({'id':'second-poster','location':'home','public':True,
                'effective_from':35,'effective_until':43,'public_text':'Turn a different patterned object.',
                'public_terms':['independent second play'],'ordinary_occasion_terms':occasion_terms(p)})
            if recursive:
                third=deepcopy(second);third['id']='third';third['ordinary_handling']['source_ref']='third-physical'
                third['ordinary_handling']['faces']=[{'hue':'blue','contour':'round','pattern':'plain'}, {'hue':'red','contour':'round','pattern':'spotted'}]
                w['material_objects']['third']=third
                charter=deepcopy(p);charter.update(id='third-play',source_ref='third-independent-charter',activity_object_ref='third',start=84,end=90,series_occurrences=2,public_notice_ref='third-poster')
                charter['required_material_context']['object_ref']='third'
                w['ordinary_occasion_charters']['third-play']=charter
                w['public_notices'].append({'id':'third-poster','location':'home','public':True,'effective_from':75,'effective_until':83,'public_text':'Try the round object.','public_terms':['independent third play'],'ordinary_occasion_terms':occasion_terms(charter)})
            r.ledger.initialize(w,[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            advance(r,4);s['stage']='own';self.assertEqual(r.step('a')['status'],'PERFORMED')
            s['stage']='form';self.assertEqual(r.step('b',requested_action='TURN_OBJECT',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
            advance(r,12);s['stage']='trial'
            r.step('a')
            a=r.ledger.actor('a')[1];self.assertFalse(a['projects'])
            self.assertEqual(sum(len(e.get('trial_history',[])) for e in a['possible_ends']),1)
            advance(r,20);self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            s['stage']='later'
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            self.assertTrue(s['offers'])
            a=r.ledger.actor('a')[1];rs=a['material_investments']
            self.assertEqual(len(rs),2)
            self.assertFalse(a['projects'])
            for record in rs:
                self.assertTrue(material_investment_standing(a,record))
                b=record['material_play_investment_basis']
                for key,ref in (('object_encounters',b['prior_trial_course']['encounter']['encounter_ref']),
                               ('participation_history',b['later_independent_course']['participation_ref']),
                               ('possible_ends',b['possible_end_ref'])):
                    cut=deepcopy(a);cut[key]=[q for q in cut[key] if q['id']!=ref]
                    self.assertFalse(material_investment_standing(cut,record))
                cut=deepcopy(a)
                for e in cut['possible_ends']:e['trial_history']=[]
                self.assertFalse(material_investment_standing(cut,record))
            self.assertFalse(r.ledger.actor('b')[1]['material_investments'])
            advance(r,28)
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            s['stage']='exercise'
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            a=r.ledger.actor('a')[1]
            elected=[q for q in a['evidence_paths'] if q.get('selected_material_play_exercise_analytic_only')]
            self.assertEqual(len(elected),int(mode!='no_election'))
            advance(r,36);s['stage']='read_second'
            self.assertEqual(r.plan('a').action,'INSPECT')
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            advance(r,44);s['stage']='receive'
            if mode=='forge':
                before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(InvalidDevelopment,'CROSS_OBJECT_PLAY_NOT_QUALIFIED'):r.step('a')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                return
            self.assertEqual(r.plan('a').action,'TURN_OBJECT')
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            self.assertEqual(bool(s['cross']),mode!='no_election')
            a=r.ledger.actor('a')[1]
            records=[q for q in a['material_investments'] if q['material_object_ref']=='second']
            self.assertEqual(len(records),int(formed))
            if records:
                record=records[0];basis=record['cross_object_play_basis']
                s['parent']=basis['prior_investment_ref'];s['child']=record['id']
                self.assertEqual(basis['source_material_object_ref'],'tile')
                self.assertEqual(basis['material_object_ref'],'second')
                self.assertEqual(record['orientation'],'WITHHOLD')
                self.assertTrue(material_investment_standing(a,record))
                for key,ref in (('material_investments',basis['prior_investment_ref']),
                                ('object_encounters',basis['actual_source_exercise']['encounter']['encounter_ref']),
                                ('participation_history',basis['actual_receiving_activity']['participation_ref'])):
                    cut=deepcopy(a);cut[key]=[q for q in cut[key] if q['id']!=ref]
                    self.assertFalse(material_investment_standing(cut,record))
                cut=deepcopy(a)
                for path in cut['evidence_paths']:path.pop('selected_material_play_exercise_analytic_only',None)
                self.assertFalse(material_investment_standing(cut,record))
            self.assertEqual(len([q for q in a['material_investments'] if q['material_object_ref']=='tile']),2)
            self.assertFalse(a['projects'])
            self.assertFalse(r.ledger.actor('b')[1]['material_investments'])
            advance(r,52);self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            s['stage']='probe';s['options'].clear()
            r.plan('a');self.assertTrue(s['options'])
            option=s['options'][-1]
            self.assertEqual(option['occasion_terms']['activity_object_ref'],'second')
            self.assertEqual(option.get('acquired_object_orientations',[]),['WITHHOLD'] if formed else [])
            self.assertEqual(len(option.get('material_exercise_choices',[])),int(formed))
            if formed:
                self.assertEqual(option['material_exercise_choices'][0]['cross_object_play_meaning'],
                    'Unlike the familiar tile, this surface feels too unsettled to keep turning.')
            if reflect:
                before=deepcopy(r.ledger.actor('a')[1]['material_investments'])
                s['stage']='reflect'
                if mode=='reflect_forge':
                    snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                    with self.assertRaises(InvalidDevelopment):r.step('a')
                    self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.ledger.events()))
                    return
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                a=r.ledger.actor('a')[1];self.assertEqual(a['material_investments'],before)
                fs=[f for f in a['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('material_affect_scope',{}).get('cross_object_ancestry')]
                self.assertEqual(len(fs),int(mode=='reflect_accept' or mediate))
                self.assertEqual(s['expressions'],0 if mode=='reflect_legacy' else 1)
                for f in fs:
                    self.assertEqual(f['lived_affect']['basis']['material_affect_scope']['material_object_ref'],'second')
                    self.assertTrue(lived_affect_standing(a,f))
                    cut=deepcopy(a);cut['material_investments']=[q for q in cut['material_investments'] if q['id']!=s['parent']]
                    self.assertFalse(lived_affect_standing(cut,f))
                self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
                if mediate:
                    # Reflection occurs during the second window; use the
                    # third ordinary occasion so it cannot be its own source.
                    advance(r,60);s['stage']='mediate'
                    if mode=='reflect_mediate_forge':
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaisesRegex(InvalidDevelopment,'MATERIAL_AFFECT_PLAY_NOT_QUALIFIED'):r.step('a')
                        self.assertEqual(snap,(r.ledger.world(),r.ledger.actors(),r.ledger.events()))
                        return
                    self.assertEqual(r.step('a')['status'],'PERFORMED')
                    a=r.ledger.actor('a')[1]
                    new=[q for q in a['material_investments'] if 'material_affect_play_basis' in q]
                    self.assertEqual(len(new),int(mode=='reflect_mediate' or recursive))
                    self.assertEqual([q for q in a['material_investments'] if 'material_affect_play_basis' not in q],before)
                    for q in new:
                        self.assertTrue(material_investment_standing(a,q))
                        self.assertEqual(q['orientation'],'SUSTAIN')
                        self.assertEqual(q['material_affect_play_basis']['affect_ref'],fs[0]['id'])
                        for kind in ('affect','receipt','product'):
                            cut=deepcopy(a)
                            if kind=='affect':cut['forms'].pop(fs[0]['id'])
                            elif kind=='receipt':
                                for path in cut['evidence_paths']:
                                    if path['event']==q['origin_event']:path['pre_event_affective_recruitment_analytic_only']=[]
                            else:
                                for memory in cut['memories']:memory['private_rehearsals']=[]
                            self.assertFalse(material_investment_standing(cut,q),kind)
                        advance(r,68);s['stage']='probe';s['options'].clear();r.plan('a')
                        self.assertTrue(s['options'])
                        option=s['options'][-1]
                        self.assertEqual(option['acquired_object_orientations'],['SUSTAIN','WITHHOLD'])
                        self.assertIn(q['id'],[c['investment_ref'] for c in option['material_exercise_choices']])
                        if recursive:s['affect_parent']=q['id']
                    if recursive:
                        s['stage']='recursive_exercise';self.assertEqual(r.step('a')['status'],'PERFORMED')
                        s['stage']='recursive_other';self.assertEqual(r.step('b',requested_action='TURN_OBJECT',object_ref=drop_in_ref('second-play',68))['status'],'PERFORMED')
                        advance(r,76);s['stage']='read_third';self.assertEqual(r.step('a')['status'],'PERFORMED')
                        advance(r,84);s['stage']='receive_third';self.assertEqual(r.step('a')['status'],'PERFORMED')
                        a=r.ledger.actor('a')[1];parent=next(q for q in a['material_investments'] if q['id']==s['affect_parent'])
                        self.assertTrue(material_investment_standing(a,parent))
                        children=[(q,k) for q in a['material_investments'] for k in ('material_play_reconstitution_basis','cross_object_play_basis') if q.get(k,{}).get('prior_investment_ref')==parent['id']]
                        self.assertEqual(len(children),2 if selected and mode!='reflect_mediate_recursive_decline' else 0)
                        for child,k in children:
                            basis=child[k];self.assertEqual(basis['prior_affect_play_meaning'],parent['affect_play_meaning'])
                            self.assertTrue(material_investment_standing(a,child))
                            cut=deepcopy(a);cut['forms'].pop(parent['material_affect_play_basis']['affect_ref'])
                            self.assertFalse(material_investment_standing(cut,child))
                            cut=deepcopy(a)
                            for path in cut['evidence_paths']:
                                if path.get('selected_material_play_exercise_analytic_only',{}).get('investment_ref')==parent['id']:path.pop('selected_material_play_exercise_analytic_only')
                            self.assertTrue(material_investment_standing(cut,parent))
                            self.assertFalse(material_investment_standing(cut,child))
                        self.assertFalse(r.ledger.actor('b')[1]['material_investments'])
                        if joint:
                            for stage in ('joint_origin','joint_exercise'):
                                s['stage']=stage;z=r.step('a');self.assertEqual((z['attempt'],z['status']),('ORIENT','PERFORMED'))
                        s['stage']='recursive_rest';self.assertEqual(r.step('a')['status'],'PERFORMED')
                        a=r.ledger.actor('a')[1];formed_rest=selected and mode not in ('reflect_mediate_recursive_decline','reflect_mediate_recursive_joint_unexercised','reflect_mediate_recursive_joint_decline')
                        self.assertEqual('new-affect-rest' in a['forms'],formed_rest)
                        if formed_rest:
                            form=a['forms']['new-affect-rest'];basis=form['historical_formation']['exercised_material_concern_use']
                            self.assertEqual(basis['source_investment_ref'],parent['id'])
                            self.assertEqual(basis['prior_affect_play_meaning'],parent['affect_play_meaning'])
                            self.assertTrue(historical_form_standing(a,form))
                            if joint:
                                s['expected_surface']=basis['source_exercise']['encounter']['received_material_variation']['surface']
                                h=form['historical_formation'];u=h['exercised_formation_uses'][0]
                                self.assertNotEqual(u['episode_ref'],basis['prior_episode_ref'])
                                self.assertEqual(h['source_form_refs'],['independent-attention'])
                                cut=deepcopy(a);p=next(p for p in cut['evidence_paths'] if p['event']==u['event_ref'])
                                p['pre_world_operative_policy_witness_analytic_only'].pop('historical_form_exercise')
                                self.assertFalse(historical_form_standing(cut,cut['forms']['new-affect-rest']))
                                self.assertTrue(historical_form_standing(cut,cut['forms']['independent-attention']))
                                self.assertTrue(material_investment_standing(cut,parent))
                                if exact_material:
                                    from um_sorok_organism.historical_formation import world_qualified_formation_view
                                    w=r.ledger.world()[1];receipt=h['exact_composition_world_receipts']['material_concern_occurrence']
                                    self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),form))
                                    self.assertEqual(receipt['use_ref'],basis['id']);self.assertEqual(receipt['act_ref'],basis['source_exercise']['encounter']['received_material_variation']['act_ref'])
                                    s['material_sign']=receipt['own_sign_ref']
                                    cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=s['material_sign']]
                                    view=world_qualified_formation_view(cut,a)
                                    self.assertFalse(historical_form_standing(view,form));self.assertTrue(historical_form_standing(view,a['forms']['independent-attention']))
                            cut=deepcopy(a);cut['forms'].pop(parent['material_affect_play_basis']['affect_ref'])
                            self.assertFalse(historical_form_standing(cut,form))
                            cut=deepcopy(a)
                            for ep in cut['evidence_paths']:
                                if ep.get('selected_material_play_exercise_analytic_only',{}).get('investment_ref')==parent['id']:ep.pop('selected_material_play_exercise_analytic_only')
                            self.assertFalse(historical_form_standing(cut,form))
                            self.assertTrue(material_investment_standing(cut,parent))
                        self.assertTrue(r.verify()['valid'])
                        r.close();r=reopen();s['stage']='recursive_rest_probe'
                        self.assertEqual(r.step('a')['attempt'],'REST' if formed_rest else 'WAIT')
                        a=r.ledger.actor('a')[1]
                        if joint:
                            s['stage']='joint_further';z=r.step('a');self.assertEqual((z['attempt'],z['status']),('ORIENT','PERFORMED'))
                            a=r.ledger.actor('a')[1];self.assertEqual('quiet-attentive-return' in a['forms'],formed_rest)
                            if formed_rest:
                                self.assertTrue(historical_form_standing(a,a['forms']['quiet-attentive-return']))
                                if exact_material:
                                    from um_sorok_organism.historical_formation import world_qualified_formation_view
                                    w=r.ledger.world()[1];f=a['forms']['quiet-attentive-return']
                                    self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                                    cut=deepcopy(w);cut['public_history']=[q for q in cut['public_history'] if q.get('primary_occurrence_cue_ref')!=s['material_sign']]
                                    self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))
                                for fid in ('new-affect-rest','independent-attention',parent['material_affect_play_basis']['affect_ref']):
                                    cut=deepcopy(a);cut['forms'].pop(fid)
                                    self.assertFalse(historical_form_standing(cut,cut['forms']['quiet-attentive-return']))
                    self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_cross_object_meaning_requires_exercised_source_and_distinct_receiving_activity(self):
        for mode in ('accept','decline','no_election','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_reflection_values_the_actual_cross_object_history_without_rewriting_it(self):
        for mode in ('reflect_accept','reflect_decline','reflect_forge','reflect_legacy','reflect_mediate','reflect_mediate_decline','reflect_mediate_forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_affect_derived_concern_becomes_constituent_of_two_distinct_further_formations(self):
        for mode in ('reflect_mediate_recursive','reflect_mediate_recursive_unselected','reflect_mediate_recursive_decline'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_independently_exercised_material_and_attentional_ingredients_constitute_one_new_practice(self):
        for mode in ('reflect_mediate_recursive_joint','reflect_mediate_recursive_joint_unexercised','reflect_mediate_recursive_joint_decline'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)

    def test_exact_mixed_material_concern_occurrence_and_descendant(self):
        for mode in ('reflect_mediate_recursive_joint','reflect_mediate_recursive_joint_unexercised','reflect_mediate_recursive_joint_decline'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode,exact_material=True)
