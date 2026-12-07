"""Private comparison is a cause of new psychological organization, not a trial."""
from copy import deepcopy
from pathlib import Path
import tempfile, unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world,canonical
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.constitution import materialize,actor_access,compose
from neighbor_runtime import NeighborEncounter
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[4]/"WORKER_RETURNS"/"SOROK-P6-ONE-LIVING-HOUSE-R1"))
import mii

PAST='I once enjoyed speaking without needing to justify myself.'
ADDRESS='The invitation might mean I can be here without achieving anything.'
PRIVATE='I am privately reconsidering what ordinary conversation means to me.'
MEANING='The earlier welcome can live differently in this new encounter.'
WORDS='I would like to share a little time.'

class PrivatePsychicReconstitution(unittest.TestCase):
    def course(self,db,mode):
        ctl={'phase':'origin','origin':None,'address':None}
        def policy(task,p):
            phase=ctl['phase'];aid=p['actor']['id'] if 'actor' in p else None
            if task=='expression':
                for secret in (PAST,ADDRESS,PRIVATE,MEANING):self.assertNotIn(secret,canonical(p))
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':return {'task':task,'speech':WORDS}
                return {'task':task,'surface':WORDS}
            if aid!='a':return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
            if task=='actor_attempt':
                if phase=='future':
                    opts=[q for q in p.get('addressed_lexical_options',[]) if q.get('project_id')=='ordinary' and q['world_request'].get('addressed_party_ref')=='visitor']
                    if opts:return {'task':task,'practical_option_id':opts[0]['option_id'],'speech_intent':'Propose ordinary company without demanding assent.'}
                    return {'task':task,'action':'WAIT'}
                if phase=='origin':
                    opts=[q for q in p['practical_options'] if q.get('project_id')=='ordinary' and q['operation']=='SPEAK']
                    if opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
                if phase in ('receive','reply'):
                    opts=[q for q in p.get('focal_encounter_options',[]) if q.get('encounter_kind')=='DIRECTED_VISITOR_SPEECH'];self.assertEqual(len(opts),1)
                    return {'task':task,'action':'ORIENT','focal_encounter_id':opts[0]['attention_id']}
                if phase=='compare' and mode not in ('no_private','forged_wait'):
                    rows=p['private_comparison_options'];a=[q for q in rows if q['remembered_content_hypothesis']==PAST and q['affect_ref'] is None];b=[q for q in rows if q['remembered_content_hypothesis']==ADDRESS and q['affect_ref'] is None];self.assertEqual((len(a),len(b)),(1,1))
                    return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':PRIVATE}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                e=p['experience'];w=p['recent_personally_lived_genesis_witnesses_analyst_only'];cur=[q for q in w if q['experience_ref']==e['ref']];cs=[]
                if phase=='origin' and e.get('own_action')=='SPEAK':
                    ctl['origin']=cur[0]['id'];cues=[q['id'] for q in e['perceived_cues'] if 'speak' in q['tags']];self.assertTrue(cues)
                    cs=[{'kind':'ADD_FORM','form':{'id':'origin','kind':'MEDIATOR','content':'familiar ordinary conversation','cues':['speak'],'enables':['SPEAK'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':cues,'prior_episode_refs':[],'source_form_refs':[]},'activity_refs':['ordinary']},{'kind':'MEMORY','content':PAST,'cue_terms':['speak']}]
                if phase=='receive' and e.get('own_action')=='ORIENT':
                    ctl['address']=cur[0]['id'];q=p['historically_possible_focal_encounter_memory'];cs=[{'kind':'MEMORY','content':ADDRESS,'cue_terms':['speech'],'focal_encounter_ref':q['focal_encounter_ref']}]
                if phase=='compare' and mode not in ('abstain','no_private','forged_wait'):
                    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec)
                    cs=[{'kind':'ADD_FORM','form':{'id':'new','kind':'MEDIATOR','content':MEANING,'cues':['speech'],'enables':[],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[],'prior_episode_refs':[ctl['origin'],ctl['address']],'source_form_refs':['origin'],'private_comparison_ref':rec['id'] if mode!='forge' else 'unperformed-comparison'},'source_links':[{'source_form_ref':'origin','relation':'RECRUITS' if mode!='withhold' else 'INHIBITS','direction':'FROM_NEW_FORM'}]}]
                if phase=='compare' and mode=='forged_wait':
                    cs=[{'kind':'ADD_FORM','form':{'id':'new','kind':'MEDIATOR','content':MEANING,'cues':['speech'],'enables':[],'scope':{'locations':['home']}},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[],'prior_episode_refs':[ctl['origin'],ctl['address']],'source_form_refs':['origin'],'private_comparison_ref':'no-private-activity'},'source_links':[{'source_form_ref':'origin','relation':'RECRUITS','direction':'FROM_NEW_FORM'}]}]
                if phase=='compare' and mode=='no_private':
                    self.assertIsNone(p['actual_private_rehearsal_analyst_only'])
                return {'task':task,'candidates':cs}
            raise AssertionError(task)
        sem=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=sem)
        try:
            a=adult('a','A');a['projects']=[{'id':'ordinary','object':'ordinary conversation','means':['SPEAK'],'cue_terms':['first_occasion'],'contextual_only':True,'status':'active'}];a['body'].update(rest=.99,nutrition=.95)
            r.ledger.initialize(blank_world(),[a,adult('b','B')]);r.cue(kind='domestic_occasion',tags=['first_occasion'],lasting_ticks=2);self.assertEqual(r.step('a')['attempt'],'SPEAK')
            ctl['phase']='idle';r.step('b');r.step('b');n=NeighborEncounter(r,'visitor',mii_module=mii);n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{who:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for who in ('a','b')}},request_id='geometry')
            n.contribute('arrive','MOVE',destination='home');n.contribute('address','SAY',target_actor_ref='a',text='Would you like to spend some time here?');ctl['phase']='receive';self.assertEqual(n.independent_actor_beat('a')['attempt'],'ORIENT')
            ctl['phase']='idle';n.contribute('leave','LEAVE');r.step('a',requested_action='REST');ctl['phase']='compare'
            before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
            if mode in ('forge','forged_wait'):
                with self.assertRaisesRegex(InvalidDevelopment,'PRIVATE_COMPARISON_FORMATION_SOURCE'):r.step('a')
                self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.ledger.events()));return
            self.assertEqual(r.step('a')['attempt'],'WAIT');a=r.ledger.actor('a')[1];formed=mode in ('approach','withhold');self.assertEqual('new' in a['forms'],formed);self.assertEqual(len(a['projects']),1)
            if formed:
                self.assertEqual(a['forms']['new']['historical_formation']['received_signs'],[])
                self.assertFalse(a['possible_ends']);f=a['forms']['new'];self.assertTrue(historical_form_standing(a,f));self.assertEqual(f['historical_formation']['reconstitutive_current_witness']['kind'],'PRIVATE_COMPARISON')
                # Neither memory, private comparison content, nor retained own
                # settlement can be silently dropped from the dependent form.
                proof=f['historical_formation']['reconstitutive_current_witness'];ref=proof['comparison_ref']
                for source in proof['source_events']:
                    bad=deepcopy(a);bad['memories']=[m for m in bad['memories'] if source not in m['origin']];self.assertFalse(historical_form_standing(bad,bad['forms']['new']))
                for kind in ('content','settlement'):
                    bad=deepcopy(a)
                    if kind=='content':next(q for m in bad['memories'] for q in m.get('private_rehearsals',[]) if q['id']==ref)['imagined_content']='rewritten'
                    else:bad['participation_history']=[p for p in bad['participation_history'] if p['event_ref']!=f['origin'][0]]
                    self.assertFalse(historical_form_standing(bad,bad['forms']['new']));self.assertTrue(historical_form_standing(bad,bad['forms']['origin']))
            r.close();r=ConstitutiveRuntime(str(db),semantic=sem);n=NeighborEncounter(r,'visitor',mii_module=mii);ctl['phase']='idle';n.contribute('return','MOVE',destination='home');n.contribute('later','SAY',target_actor_ref='a',text='There is time for a little company.');ctl['phase']='future';out=n.independent_actor_beat('a');self.assertEqual(out['attempt'],'SPEAK' if mode=='approach' else 'WAIT');self.assertEqual(out['status'],'PERFORMED')
            view=n.private_surface(n.new_private_profile());v=canonical(view)
            if mode=='approach':
                utterances=[q for q in view['mandatory'] if q.get('spoken_text')==WORDS]
                self.assertEqual(len(utterances),1);self.assertEqual(utterances[0]['lexical_acquisition_route'],'VOLUNTARILY_ADDRESSED_TO_SELF')
                ctl['phase']='idle';snap=r.ledger.actors();answer=n.contribute('answer','SAY',target_actor_ref='a',text='Yes, I would enjoy a quiet moment.');self.assertEqual(answer['status'],'PERFORMED');self.assertEqual(snap,r.ledger.actors())
                ctl['phase']='reply';self.assertEqual(n.independent_actor_beat('a')['attempt'],'ORIENT')
            else:self.assertNotIn('VOLUNTARILY_ADDRESSED_TO_SELF',v)
            self.assertNotIn(PRIVATE,v);self.assertNotIn(MEANING,v);self.assertNotIn(PRIVATE,canonical(r.ledger.world()[1]));self.assertTrue(r.verify()['valid'])
            print('H36',mode,out['attempt'],flush=True)
        finally:r.close()
    def test_private_organization_and_reciprocal_return(self):
        with tempfile.TemporaryDirectory() as d:
            for mode in ('approach','withhold','abstain','no_private','forge','forged_wait'):
                with self.subTest(mode=mode):self.course(Path(d)/mode,mode)
