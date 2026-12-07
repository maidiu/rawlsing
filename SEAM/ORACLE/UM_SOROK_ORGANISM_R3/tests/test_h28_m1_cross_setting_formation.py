"""One continuing adult: received home care becomes a historical ingredient of
locally exercised workshop production, not permission or portable care means.
Controlled semantic proposals; authored material grant; independent world owner.
"""
import tempfile,unittest,shutil
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,exercised_formation_source_rows
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.material_conjunction import admit_authored_structural_history

class CrossSettingFormation(unittest.TestCase):
    def test_actual_cross_setting_new_purpose(self):
        ctl={'phase':'first','mode':'formed','offers':[]}
        def policy(task,p):
            aid=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid=='other' and phase=='other_inspect':
                    rows=[q for q in p['practical_options'] if q['operation']=='INSPECT' and
                          q['world_request'].get('material_object_ref')==ctl['product'] and q.get('project_id') is None]
                    self.assertEqual(len(rows),1,rows);return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid!='worker':return {'task':task,'action':'WAIT'}
                op,pid={'first':('CARE','morning'),'exercise':('CARE','morning'),
                    'receive':('MAKE_OBJECT','work'),'later':('MAKE_OBJECT','new_work')}.get(phase,('WAIT',None))
                rows=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid]
                if phase=='later':
                    courses=[c for o in p['options'] if o['action']==op for c in o.get('project_courses',[]) if c['project_id']==pid]
                    if not any('FORM_LINK:new_work_form' in c.get('recruitment_basis',[]) for c in courses):
                        return {'task':task,'action':'WAIT'}
                self.assertEqual(len(rows),1,(phase,rows,p.get('practical_options')))
                return {'task':task,'practical_option_id':rows[0]['option_id']}
            if task!='development':raise AssertionError(task)
            ex=p['experience'];cs=[]
            if aid=='worker' and phase=='first':
                cues=[q['id'] for q in ex['perceived_cues'] if q['kind']=='performed_care' or q.get('source_actor')=='nadia']
                cs=[{'kind':'ADD_FORM','form':{'id':'home_care','kind':'RELATIONAL_INVESTMENT',
                    'content':'Leaving a moment for someone else to use what I have made possible.',
                    'cues':['nadia'],'enables':['CARE'],'scope':{'locations':['home'],'counterpart':'nadia'}},
                    'formation_basis':{'experience_ref':ex['ref'],'cue_refs':cues,'prior_episode_refs':[],'source_form_refs':[]},
                    'activity_refs':['morning']}]
            if aid=='worker' and phase=='receive':
                offers=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='home_care'];ctl['offers']=deepcopy(offers)
                if mode in ('abstain','unexercised','injected','blocked'):return {'task':task,'candidates':[]}
                signs=[q for q in ex['perceived_cues'] if q.get('kind')=='performed_make_object' and q.get('source_actor')=='worker']
                self.assertTrue(signs,ex['perceived_cues'])
                # Use actual local sign tags, not the former recipient or care cue.
                sign=signs[-1];cue='make_object' if 'make_object' in sign.get('tags',[]) else sign['kind']
                # A worked object is independently present on later turns.
                if 'material_object' in sign.get('tags',[]):cue='material_object'
                b={'experience_ref':ex['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}
                if mode not in ('independent','independent_unexercised'):
                    q,=offers;b.update(prior_episode_refs=[q['prior_episode_ref']],source_form_refs=['home_care'],exercised_form_source_refs=['home_care'])
                if mode=='forge':b['prior_episode_refs']=[ctl['wrong_episode']]
                form={'id':'new_work_form','kind':'MEDIATOR','content':'Make another useful object so that another person can have something to work with.',
                      'cues':[cue],'enables':['MAKE_OBJECT'],'scope':{'locations':['workshop']}}
                if mode=='alien':form['enables']=['CARE']
                if mode=='scope':form['scope']={'locations':['home','workshop']}
                cs=[{'kind':'ADD_FORM','form':form,'formation_basis':b,
                     'new_undertaking':{'id':'new_work','object':'Make further usable things','motive':'Leave another person real usable material','means':form['enables'],'priority':.9}}]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def open_rt(path):return ConstitutiveRuntime(str(path),semantic=svc)
        def state(r):return r.ledger.actor('worker')[1]
        def world(r):return r.ledger.world()[1]
        def deny(r):
            v,w=r.ledger.world();now=w['clock'];ref='fiction:workshop-restriction'
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':ref,
                  'positions':[{'id':ref+':closed','actor':'worker','field':ref,'value':'closed','source_ref':ref,'effective_from':now,'effective_until':None}],
                  'rules':[{'id':ref,'operation':'MAKE_OBJECT','location':'workshop','source_ref':ref,'effective_from':now,'effective_until':None,
                            'all_of':[{'kind':'RECORDED_POSITION','field':ref,'equals':'open'}]}]}
            r.ledger.seal_source(ref,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
            v,w=r.ledger.world();admit_authored_structural_history(w,set(r.ledger.actors()),spec)
            r.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_WORK_CONDITION',None,{'source_ref':ref,'not_actor_experience':True})
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);seed=root/'seed.db';r=open_rt(seed)
            w=blank_world();w['sites']['workshop']['stock']=12;w['sites']['workshop']['material_use_grants']=['worker']
            a=adult('worker','Worker');a['body']['rest']=.99
            a['projects']=[{'id':'morning','object':'ordinary care','means':['CARE'],'addressed_party_ref':'nadia','status':'active'},
                           {'id':'work','object':'ordinary workshop production','means':['MAKE_OBJECT'],'status':'active'}]
            n=newborn('nadia','Nadia');n['body']['comfort']=.2
            other=adult('other','Other','workshop')
            r.ledger.initialize(w,[a,n,other]);self.assertEqual(r.step('worker')['status'],'PERFORMED')
            first=state(r);ctl['wrong_episode']=first['lived_genesis_episodes'][-1]['id'];self.assertIn('home_care',first['forms'])
            r.close()
            for mode in ('formed','abstain','independent','independent_unexercised','unexercised','injected','forge','alien','scope','blocked','denied_later'):
                with self.subTest(mode=mode):
                    db=root/(mode+'.db');shutil.copyfile(seed,db);r=open_rt(db);ctl.update(mode=mode,phase='exercise',offers=[])
                    try:
                        if mode in ('unexercised','independent_unexercised'):r.step('worker',requested_action='CARE',target='nadia')
                        else:self.assertEqual(r.step('worker')['status'],'PERFORMED')
                        rows=exercised_formation_source_rows(state(r),state(r)['forms']['home_care'],'home',world(r)['clock']+1)
                        self.assertEqual(bool(rows),mode not in ('unexercised','independent_unexercised'))
                        ctl['phase']='quiet';self.assertEqual(r.step('worker',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                        r.step('worker',requested_action='REST');r.step('worker',requested_action='REST')
                        self.assertNotIn('home_care',{q['id'] for q in r.situated('worker')['recruited']})
                        if mode=='blocked':deny(r)
                        ctl['phase']='receive';stock=world(r)['sites']['workshop']['stock'];snap=(world(r),r.ledger.actors(),r.verify()['events'])
                        if mode in ('forge','alien','scope'):
                            with self.assertRaisesRegex(InvalidDevelopment,'H01_FORMATION_'):r.step('worker')
                            self.assertEqual(snap,(world(r),r.ledger.actors(),r.verify()['events']));continue
                        outcome=r.step('worker',requested_action='MAKE_OBJECT') if mode=='injected' else r.step('worker')
                        self.assertEqual((outcome['attempt'],outcome['status']),('MAKE_OBJECT','BLOCKED' if mode=='blocked' else 'PERFORMED'))
                        self.assertEqual(world(r)['sites']['workshop']['stock'],stock-2*int(mode!='blocked'))
                        self.assertEqual(bool(ctl['offers']),mode not in ('unexercised','independent_unexercised','injected','blocked'))
                        a=state(r);formed=mode in ('formed','independent','independent_unexercised','denied_later');self.assertEqual('new_work_form' in a['forms'],formed)
                        if formed:
                            f=a['forms']['new_work_form'];b=f['historical_formation'];self.assertTrue(historical_form_standing(a,f))
                            if mode in ('formed','denied_later'):
                                use,=b['exercised_formation_uses'];self.assertEqual((use['location'],use['operation']),('home','CARE'))
                                rec=b['cross_setting_exercised_formation_receipt'];self.assertEqual((rec['location'],rec['operation']),('workshop','MAKE_OBJECT'))
                                for event in (use['event_ref'],b['event']):
                                    bad=deepcopy(a);bad['evidence_paths']=[x for x in bad['evidence_paths'] if x['event']!=event]
                                    self.assertFalse(historical_form_standing(bad,f))
                                bad=deepcopy(a);bad['forms']['new_work_form']['historical_formation'].pop('cross_setting_exercised_formation_receipt')
                                self.assertFalse(historical_form_standing(bad,bad['forms']['new_work_form']))
                            self.assertNotIn('new_work_form',r.ledger.actor('other')[1]['forms'])
                        snap=(world(r),r.ledger.actors());r.close();r=open_rt(db);self.assertEqual(snap,(world(r),r.ledger.actors()))
                        if mode=='denied_later':deny(r)
                        ctl['phase']='later';before=world(r)['sites']['workshop']['stock'];objects=set(world(r)['material_objects']);result=r.step('worker')
                        self.assertEqual(result['attempt'],'MAKE_OBJECT' if formed else 'WAIT');self.assertEqual(world(r)['sites']['workshop']['stock'],before-2*int(formed and mode!='denied_later'))
                        if formed:
                            p=next(p for p in state(r)['projects'] if p['id']=='new_work');self.assertEqual(p['operational_history'][-1]['performed_status'],'BLOCKED' if mode=='denied_later' else 'PERFORMED')
                            self.assertTrue(historical_form_standing(state(r),state(r)['forms']['new_work_form']))
                            if mode!='denied_later':
                                product,=set(world(r)['material_objects'])-objects;ctl['product']=product;ctl['phase']='other_inspect'
                                self.assertEqual(world(r)['material_objects'][product]['owner'],'workshop_steward')
                                other_result=r.step('other');self.assertEqual((other_result['attempt'],other_result['status']),('INSPECT','PERFORMED'))
                                self.assertNotIn('new_work_form',r.ledger.actor('other')[1]['forms'])
                        self.assertTrue(r.verify()['valid']);print('H28',mode,'offer',bool(ctl['offers']),'formed',formed,'later',result['attempt'],'stock',world(r)['sites']['workshop']['stock'],flush=True)
                    finally:r.close()
