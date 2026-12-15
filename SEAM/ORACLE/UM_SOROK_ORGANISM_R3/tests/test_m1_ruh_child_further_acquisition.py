"""RŪḤ: an immature organism's own activity becomes a further source.

No adult backfill, motif, lexical concept, measured milestone, or assumed
healthy developmental trajectory. Actual feeding and rest are ordinary
material preconditions in this sourcefree court, not a psychological law.
"""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy

from um_sorok_organism.types import newborn,adult,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment


class ChildFurtherAcquisition(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'practice','count':0,'offers':[],'descendants':[]}
        fid='recurrent-bodily-organization'
        def model(task,p):
            if task=='expression':return {'task':task,'surface':'An ordinary interval.'}
            if p.get('actor',{}).get('id')!='nadia':
                return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
            stage=state['stage']
            if task=='actor_attempt':
                if stage=='exercise':
                    rows=[(o,q) for o in p['practical_options'] if o['operation']=='PRACTICE'
                          for q in o.get('historical_form_exercise_choices',[]) if q['source_form_ref']==fid]
                    self.assertEqual(len(rows),1)
                    o,q=rows[0]
                    return {'task':task,'practical_option_id':o['option_id'],
                            'historical_form_exercise_ref':q['id']}
                return {'task':task,'action':'PRACTICE' if stage=='practice' else 'REST'}
            if task!='development':raise AssertionError(task)
            e=p['experience']
            if e.get('status')!='PERFORMED':return {'task':task,'candidates':[]}
            if stage=='receive' and e.get('own_action')=='REST':
                rows=[q for q in p.get('historically_exercised_formation_sources',[])
                      if q['source_form_ref']==fid and q.get('actual_use_kind')=='EXPLICIT_PROJECT_FREE_FORM_EXERCISE']
                state['descendants'].extend(deepcopy(rows));q,=rows
                sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_rest' and c.get('source_actor')=='nadia')
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{
                    'id':'rest-after-bodily-exercise','kind':'TENSION','content':'A bodily possibility can be suspended and resumed.',
                    'access':'tacit','cues':['performed_rest'],'enables':['REST'],
                    'scope':{'locations':['home']},'tendencies':[{'action':'REST','polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                       'source_form_refs':[fid],'exercised_form_source_refs':[fid],
                       'prior_episode_refs':[q['prior_episode_ref']]}}]}
            if stage!='practice' or e.get('own_action')!='PRACTICE':return {'task':task,'candidates':[]}
            state['count']+=1;count=state['count']
            sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_practice' and c.get('source_actor')=='nadia')
            other=next(c for c in e['perceived_cues'] if c['kind']=='coactor_present' and c.get('source_actor')=='mother')
            def ingredient(n):
                return {'kind':'ADD_FORM','form':{'id':'lived-movement-'+str(n),'kind':'TENSION',
                    'content':'Continued movement' if n==1 else 'Hesitation within movement',
                    'access':'tacit','cues':['coactor_present'],'enables':['PRACTICE'],
                    'scope':{'locations':['home'],'counterpart':'mother'},
                    'tendencies':([{'action':'PRACTICE','polarity':'APPROACH' if n==1 else 'WITHHOLD'}]
                                  if mode!='no_second_current' or n==1 else [])},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id'],other['id']],
                         'prior_episode_refs':[],'source_form_refs':[]}}
            if count==1:
                return {'task':task,'candidates':[ingredient(1),ingredient(2)] if mode=='same_origin' else [ingredient(1)]}
            if count==2 and mode!='same_origin':return {'task':task,'candidates':[ingredient(2)]}
            offers=[q for q in p.get('historically_possible_recurrent_formations',[])
                    if q.get('configuration_kind')=='EXACT_OPERATIVE_DIRECT_CURRENT_RECURRENCE']
            if count==14:
                state['offers']=deepcopy(offers)
                if mode in ('decline','no_second_current','same_origin'):return {'task':task,'candidates':[]}
                if mode=='company_variation':
                    q,=[q for q in offers if q.get('company_variation')]
                    self.assertEqual({tuple(x) for x in q['company_variation']['company_fields']},
                                     {('mother',),('father','mother')})
                else:
                    q,=offers
                self.assertEqual(q['receiving_operation'],'PRACTICE')
                self.assertGreaterEqual(len(q['prior_episode_refs']),3)
                return {'task':task,'candidates':[{'kind':'ADD_FORM','form':{
                    'id':fid,'kind':'TENSION','content':'Repeated movement may continue despite hesitation.',
                    'access':'tacit','cues':['performed_practice'],'enables':['PRACTICE'],
                    'scope':{'locations':['home']},'tendencies':[{'action':'PRACTICE','polarity':'APPROACH'}]},
                    'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['current_sign_ref']],
                         'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[],
                         'recurrent_configuration_basis_ref':'invented' if mode=='forge' else q['id']}}]}
            return {'task':task,'candidates':[]}

        svc=ValidatingSemanticService(CallbackLLMProvider(model))
        r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            w=blank_world();w['sites']['home']['food']=40
            w['holdings']={'mother':{'food':30}}
            n=newborn('nadia','Nadia');m=adult('mother','Mother')
            people=[n,m]
            if mode=='company_variation':people.append(adult('father','Father',location='workshop'))
            r.ledger.initialize(w,people)
            for j in range(14):
                if mode=='company_variation' and j in (5,10):
                    self.assertEqual(r.step('father',requested_action='MOVE',
                        object_ref='home' if j==5 else 'workshop')['status'],'PERFORMED')
                if j%3==0:
                    state['stage']='feed'
                    self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                    self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                    state['stage']='rest'
                    self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                    self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                state['stage']='practice'
                if j==13 and mode=='forge':
                    before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    with self.assertRaises(InvalidDevelopment):r.step('nadia')
                    self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']))
                    return
                result=r.step('nadia')
                self.assertEqual((result['attempt'],result['status']),('PRACTICE','PERFORMED'))
                n=r.ledger.actor('nadia')[1]
                # Fixture scope, not a human developmental health threshold.
                self.assertGreater(n['body']['nutrition'],.35)
            offered=mode not in ('no_second_current','same_origin')
            self.assertEqual(bool(state['offers']),offered)
            n=r.ledger.actor('nadia')[1];world=r.ledger.world()[1]
            self.assertEqual(fid in n['forms'],mode in ('admit','company_variation'))
            self.assertEqual(n['role'],'child')
            self.assertEqual(n['body']['language'],0.)
            self.assertFalse(n['projects'])
            self.assertFalse(n['relational_motifs'])
            self.assertTrue(world['material_feeding_events'])
            if mode in ('admit','company_variation'):
                f=n['forms'][fid];b=f['historical_formation']['recurrent_configuration_basis']
                self.assertTrue(historical_form_standing(n,f))
                self.assertTrue(f['historical_formation']['retained_prior_episode_dependency'])
                if mode=='company_variation':
                    self.assertIn('company_variation',b)
                    cut=deepcopy(n)
                    variant_event=next(e['event_ref'] for e in cut['lived_genesis_episodes']
                        if e['event_ref'] in b['prior_event_refs'] and
                        any(q.get('source_actor')=='father' for q in e.get('personally_perceived_sign_sources',[])))
                    next(p for p in cut['evidence_paths'] if p['event']==variant_event).pop('situated_coactivation_analytic_only')
                    self.assertFalse(historical_form_standing(cut,f))
                # The actual recurrent currents and their sources, not just
                # repetition, are necessary. Existing first powers survive.
                cut=deepcopy(n);event=b['prior_event_refs'][0]
                path=next(p for p in cut['evidence_paths'] if p['event']==event)
                path.pop('situated_coactivation_analytic_only')
                self.assertFalse(historical_form_standing(cut,f))
                self.assertTrue(historical_form_standing(cut,cut['forms']['lived-movement-1']))
                cut=deepcopy(n);cut['forms']['lived-movement-2']['tendencies'][0]['polarity']='APPROACH'
                self.assertFalse(historical_form_standing(cut,f))
                self.assertIn(fid,{q['id'] for q in compose(materialize(n,world),actor_access(n,world)).recruited})
                r.close();r=ConstitutiveRuntime(str(db),semantic=svc)
                state['stage']='exercise'
                q=r.step('nadia');self.assertEqual((q['attempt'],q['status']),('PRACTICE','PERFORMED'))
                state['stage']='receive'
                self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                n=r.ledger.actor('nadia')[1];world=r.ledger.world()[1]
                g=n['forms']['rest-after-bodily-exercise']
                self.assertTrue(historical_form_standing(n,g))
                self.assertEqual(g['historical_formation']['qualified_operations'],['REST'])
                self.assertIn(g['id'],{q['id'] for q in compose(materialize(n,world),actor_access(n,world)).recruited})
                self.assertEqual(len(state['descendants']),1)
                self.assertFalse(n['projects'])
            self.assertTrue(r.verify()['valid'])
        finally:r.close()

    def test_direct_recurrence_and_further_child_acquisition(self):
        for mode in ('admit','decline','no_second_current','same_origin','forge','company_variation'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:
                self.arm(Path(d)/'life.db',mode)


if __name__=='__main__':unittest.main()
