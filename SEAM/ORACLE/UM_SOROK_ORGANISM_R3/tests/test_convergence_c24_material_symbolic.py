"""Native aggregate formation -> exact received symbolic appropriation."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from um_sorok_organism.slow_recurrence import _other_symbolic_target
from um_sorok_organism.constitution import materialize,actor_access,compose

class MaterialSymbolic(unittest.TestCase):
    def test_native_aggregate_then_addressed_meaning(self):
        self.arm(False)

    def test_native_aggregate_competing_symbolic_participation(self):
        self.arm(True)

    def test_native_material_symbolic_recursive_becoming(self):
        self.arm(False,recursive=True)

    def arm(self,competition,recursive=False):
        stage={'op':'SIGNAL','form':False,'speech':False,'other':None,'reply':'SPEAK','vocal':False};seen=[]
        def cb(task,p):
            aid=p.get('actor',{}).get('id')
            if task=='expression':
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':return {'task':task,'speech':'Rest can open a new beginning.' if stage.get('second') else 'A movement can become a song.'}
                return {'task':task,'surface':'Ordinary play.'}
            if task=='actor_attempt':
                if aid!='nadia':
                    if p.get('requesting_actor'):return {'task':task,'action':stage['reply']}
                    if not stage['speech']:return {'task':task,'action':'REST'}
                    q,=[q for q in p.get('addressed_lexical_options',[]) if q['world_request'].get('addressed_party_ref')=='nadia' and q.get('project_id') is None]
                    return {'task':task,'practical_option_id':q['option_id'],'speech_intent':'Speak to Nadia.'}
                if stage.get('exercise'):
                    rows=[(o,q) for o in p['practical_options'] for q in o.get('historical_form_exercise_choices',[]) if o['operation']==('REST' if stage.get('second') else 'SING') and q['source_form_ref']==('song-rest' if stage.get('second') else 'play')]
                    self.assertEqual(len(rows),1,p['practical_options']);o,q=rows[0]
                    return {'task':task,'practical_option_id':o['option_id'],'historical_form_exercise_ref':q['id']}
                if stage['op']=='SIGNAL' and stage['other']:
                    q,=[q for q in p['practical_options'] if q.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION' and q['world_request']['addressed_party_ref']==stage['other']]
                    return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':stage['op']}
            if task!='development':raise AssertionError(task)
            cs=list(p.get('historically_possible_social_vocal_development',[])) if stage['vocal'] else [];e=p['experience']
            if aid=='nadia' and stage['form']:
                rows=[q for q in p.get('historically_possible_aggregate_practice_formations',[]) if q['source_operation']=='PRACTICE']
                if rows:
                    q=rows[0];sign=next(c for c in e['perceived_cues'] if c['id']==q['current_sign_ref'])
                    cs.append({'kind':'ADD_FORM','form':{'id':'play','kind':'PRACTICE','content':'Familiar motion opens into song.','cues':[sign['kind']],'enables':['SING'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[],'aggregate_practice_basis_ref':q['id'],'aggregate_recruitment_mode':'INHABITED_LOCAL_CONTEXT'}})
            if aid=='nadia' and stage['speech'] and e.get('status')=='OBSERVED':
                target='song-rest' if stage.get('second') else 'play'
                rows=[(q,t) for q in p.get('historically_possible_symbolic_recognitions',[]) for t in q['targets'] if t['form_ref']==target]
                seen.extend(deepcopy(rows))
                if rows:
                    q,t=rows[0]
                    cs.append({'kind':'ADD_FORM','form':{'id':'rest-meaning' if stage.get('second') else 'song-meaning','kind':'MEDIATOR','content':'Rest can open a new beginning.' if stage.get('second') else 'Song is a way to enjoy movement.','cues':['speech'],'scope':{'locations':['home']},'enables':[],'access':'articulated'},'source_links':[{'source_form_ref':target,'relation':'COMPETES' if competition else 'RECRUITS','direction':'FROM_NEW_FORM'}],'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],'prior_episode_refs':[t['origin_episode_ref']],'source_form_refs':[target],'retain_current_receipt_witness':True,'symbolic_recognition_basis_ref':q['id']}})
            if aid=='nadia' and stage.get('receive'):
                second=stage.get('second')
                rows=[q for q in p.get('historically_possible_symbolic_participations',[]) if q['target_ref']==('song-rest' if second else 'play') and q['mediator_ref']==('rest-meaning' if second else 'song-meaning')]
                self.assertEqual(len(rows),1,p.keys());q=rows[0]
                self.assertEqual((q['source_operation'],q['receiving_operation'],q['target_formation_kind']),(('REST','SING','ACTUALLY_FORMED_SYMBOLIC_PARTICIPATION') if second else ('SING','REST','AGGREGATE_PRACTICE')))
                self.assertEqual(q['edge'].get('competing_relation'),'COMPETES' if competition else None)
                cs.append({'kind':'ADD_FORM','form':{'id':'song-return' if second else 'song-rest','kind':'TENSION','content':'Rest can let song begin again.' if second else 'Rest can sustain the pleasure of song.','cues':['performed_sing' if second else 'performed_rest'],'scope':{'locations':['home']},'enables':['SING' if second else 'REST'],'tendencies':[{'action':'SING' if second else 'REST','polarity':'APPROACH'}]},'formation_basis':{'experience_ref':e['ref'],'cue_refs':q['current_sign_refs'],'prior_episode_refs':[q['source_episode_ref']],'source_form_refs':[q['mediator_ref'],q['target_ref']],'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True,'symbolic_participation_basis_ref':q['id']}})
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
            try:
                m=adult('mother','Mother','workshop');m['forms']['speech']={'id':'speech','actor':'mother','kind':'PRACTICE','content':'Speaking','enables':['SPEAK'],'origin':['sourcefree-fictional-adult-fixture'],'cues':[],'always_recruitable':True,'scope':{},'access':'tacit','lifecycle':'ACTIVE','strength':.5}
                father=adult('father','Father','workshop')
                for person in (m,father):person['projects']=[{'id':'vocal:'+person['id'],'object':'vocal and care activity','means':['SPEAK','FEED'],'priority':.2,'cue_terms':['home'],'status':'active'}]
                r.ledger.initialize(blank_world(),[newborn('nadia','Nadia'),m,father])
                def child():return r.ledger.actor('nadia')[1]
                def period(op,days):
                    ref=next(e['id'] for e in child()['power_exercises'] if e['operation']==op and e.get('actor_selected_preproject_exercise'))
                    start=r.ledger.world()[1]['clock'];source=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','start_clock':start,'end_clock':start+days,'max_hours_per_active_day':1,'description':'bounded bodily exploration','operation':op,'preproject_exercise_ref':ref})['source_ref']
                    return r.background(days,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','source_ref':source,'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':op,'mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}])['period']
                self.assertEqual(r.step('nadia')['status'],'PERFORMED');period('SIGNAL',100-child()['age_days'])
                stage['op']='PRACTICE';self.assertEqual(r.step('nadia')['status'],'PERFORMED');covered=period('PRACTICE',125-child()['age_days'])
                r.background(160-child()['age_days']);stage.update(op='SING',form=True);self.assertEqual(r.step('nadia')['status'],'PERFORMED');stage['form']=False
                a=child();w=r.ledger.world()[1];f=a['forms']['play'];b=f['historical_formation']['aggregate_practice_basis']
                self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                origin,detail=_other_symbolic_target(a,f['historical_formation'],'home',w['clock']+1)
                self.assertEqual(origin['id'],b['receiving_episode_ref']);self.assertEqual(detail['historical_constituents']['practice_ref'],covered['qualified_aggregate_practice_refs'][0])
                self.assertIsNone(_other_symbolic_target(a,f['historical_formation'],'home',origin['clock']))
                cut=deepcopy(a);next(e for e in cut['lived_genesis_episodes'] if e['id']==origin['id'])['clock']+=1
                self.assertIsNone(_other_symbolic_target(cut,f['historical_formation'],'home',w['clock']+1))
                self.assertEqual(r.step('mother',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                r.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY','source_ref':'fictional local address','paths':[{'observer':x,'source_actor':y,'location':'home','from_clock':w['clock'],'through_clock':w['clock']+20,'hearing':True,'sound_path':'audible','visual':True,'light':'lit','sightline':'unobstructed','facing':'source'} for x,y in [('nadia','mother'),('mother','nadia')]]})
                stage['speech']=True;self.assertEqual(r.step('mother')['status'],'PERFORMED')
                # A young child's actual audible speech does not yet supply words.
                self.assertFalse(seen);self.assertNotIn('song-meaning',child()['forms'])
                stage.update(speech=False,vocal=True,op='SIGNAL',other='father',reply='FEED')
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                r.background(180-child()['age_days'])
                self.assertEqual(r.step('nadia')['coactor'],'FEED')
                stage['reply']='SPEAK';self.assertEqual(r.step('nadia')['coactor'],'SPEAK');r.background(14)
                stage['other']='mother';self.assertEqual(r.step('nadia')['coactor'],'SPEAK')
                r.background(450-child()['age_days'])
                for i in range(4):
                    stage.update(op='REST',other=None);r.step('nadia');r.step('father');r.step('mother')
                    stage.update(op='SIGNAL',other='father' if i%2==0 else 'mother')
                    self.assertEqual(r.step('nadia')['coactor'],'SPEAK');r.background(14)
                self.assertEqual(child()['body']['language'],.35)
                w=r.ledger.world()[1]
                r.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY','source_ref':'later mature local address','paths':[{'observer':x,'source_actor':y,'location':'home','from_clock':w['clock'],'through_clock':w['clock']+20,'hearing':True,'sound_path':'audible','visual':True,'light':'lit','sightline':'unobstructed','facing':'source'} for x,y in [('nadia','mother'),('mother','nadia')]]})
                stage.update(speech=True,vocal=False);self.assertEqual(r.step('mother')['status'],'PERFORMED')
                a=child();w=r.ledger.world()[1];self.assertTrue(seen);self.assertEqual(seen[-1][1]['target_formation_kind'],'AGGREGATE_PRACTICE')
                g=a['forms']['song-meaning'];self.assertTrue(historical_form_standing(materialize(a,w),g))
                self.assertIn(g['id'],{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited})
                if competition:
                    sit=compose(materialize(a,w),actor_access(a,w))
                    self.assertIn('play',{q['id'] for q in sit.recruited})
                    self.assertIn({'a':'song-meaning','b':'play','reason':'ADMITTED_COMPETITION'},sit.disagreements)
                stage.update(speech=False,exercise=True,other=None);self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                stage.update(exercise=False,receive=True,op='REST');self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                a=child();w=r.ledger.world()[1];h=a['forms']['song-rest'];basis=h['historical_formation']['symbolic_participation_basis']
                self.assertTrue(historical_form_standing(materialize(a,w),h))
                for sign in [basis['current_sign_refs'][0],next(q['cue_ref'] for ep in a['lived_genesis_episodes'] if ep['id']==basis['source_episode_ref'] for q in ep['personally_perceived_sign_sources'] if q['kind']=='performed_sing' and q['source_actor']=='nadia')]:
                    cut=deepcopy(w);cut['public_history']=[row for row in cut['public_history'] if row.get('primary_occurrence_cue_ref')!=sign]
                    self.assertFalse(historical_form_standing(materialize(a,cut),h));self.assertTrue(historical_form_standing(materialize(a,cut),g))
                if recursive:
                    stage.update(second=True,receive=False,speech=True)
                    self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    a=child();w=r.ledger.world()[1];g2=a['forms']['rest-meaning'];self.assertTrue(historical_form_standing(materialize(a,w),g2))
                    stage.update(speech=False,exercise=True);self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    stage.update(exercise=False,receive=True,op='SING');self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    a=child();w=r.ledger.world()[1];h2=a['forms']['song-return'];basis2=h2['historical_formation']['symbolic_participation_basis']
                    self.assertTrue(historical_form_standing(materialize(a,w),h2))
                    for source,prior_form in [(basis,h),(basis2,h2)]:
                        cut=deepcopy(w);cut['public_history']=[row for row in cut['public_history'] if row.get('primary_occurrence_cue_ref') not in source['current_sign_refs']]
                        self.assertFalse(historical_form_standing(materialize(a,cut),h2))
                        self.assertEqual(historical_form_standing(materialize(a,cut),h),prior_form==h2)
                    self.assertIn(h2['id'],{q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited})
                bad=deepcopy(w);bad['historical_periods']=[]
                self.assertFalse(historical_form_standing(materialize(a,bad),g));self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid']);r.close()
