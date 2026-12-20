"""Same acquired graph constructor, different life; no new operation or project."""
import tempfile, unittest, json
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.historical_formation import historical_form_standing

class RecursiveReconstitution(unittest.TestCase):
    def arm(self,db,child,mode):
        aid='nadia' if child else 'parent'
        op='ORIENT' if child else 'SPEAK'
        passive=mode.startswith('passive')
        ctl={'phase':'origin','refs':{},'attempts':0}
        first='rhythm returning' if child else 'an ordinary shared silence becomes welcoming'
        second='rhythm without approach' if child else 'the welcome need not be answered aloud'
        def policy(task,p):
            if task=='expression':
                self.assertNotIn(first,str(p));self.assertNotIn(second,str(p))
                return {'task':task,'surface':'Here we are.'}
            if task=='actor_attempt':
                if p['actor']['id']=='other':return {'task':task,'action':'WAIT' if ctl['phase'] in ('other_wait','meaning') else 'REST'}
                if ctl['phase']=='revision':return {'task':task,'action':'REST'}
                if ctl['phase'] in ('origin','exercise'):
                    ctl['attempts']+=1
                    opts=[x for x in p['practical_options'] if x.get('project_id')=='ordinary' and x['operation']==op]
                    if opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                ex=p['experience'];phase=ctl['phase']
                if p['actor']['id']!=aid or phase not in ('origin','meaning','revision') or ex.get('own_action')!=(op if phase=='origin' else None if passive else 'REST' if phase=='revision' else 'WAIT'):
                    return {'task':task,'candidates':[]}
                tag={'origin':op.lower(),'meaning':'wait','revision':'rest'}[phase]
                cues=[q['id'] for q in ex['perceived_cues'] if tag in q['tags']]
                if not cues:return {'task':task,'candidates':[]}
                episodes=p['recent_personally_lived_genesis_witnesses_analyst_only'];current=[e for e in episodes if e['experience_ref']==ex['ref']]
                if passive and phase!='origin':
                    self.assertEqual(ex['status'],'OBSERVED');self.assertIsNone(ex['own_action'])
                else:
                    self.assertEqual(len(current),1,(phase,episodes));ctl['refs'][phase]=current[0]['id']
                if phase=='meaning' and mode=='abstain':return {'task':task,'candidates':[]}
                if phase=='revision' and mode not in ('recursive','passive_recursive'):return {'task':task,'candidates':[]}
                form={'id':phase,'kind':'MEDIATOR','content':{'origin':'familiar occasion','meaning':first,'revision':second}[phase],
                      'cues':[tag],'enables':[op] if phase=='origin' else [],'scope':{'locations':['home']},'access':'tacit'}
                target={'meaning':'origin','revision':'meaning'}.get(phase)
                basis={'experience_ref':ex['ref'],'cue_refs':cues,'prior_episode_refs':[ctl['refs'][target]] if target=='origin' else [],'source_form_refs':[] if not target else [target]}
                c={'kind':'ADD_FORM' if phase!='revision' else 'DIFFERENTIATE','form':form,'formation_basis':basis}
                if not target:c['activity_refs']=['ordinary']
                else:c['source_links']=[{'source_form_ref':target,'relation':'RECRUITS' if phase=='meaning' else 'INHIBITS','direction':'FROM_NEW_FORM'}]
                if phase=='meaning' and mode=='forged':basis['prior_episode_refs']=['nonexistent']
                return {'task':task,'candidates':[c]}
            raise ValueError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
        def actor():return r.ledger.actor(aid)[1]
        def recruited():return {x['id'] for x in r.situated(aid)['recruited']}
        def exercise():
            ctl['phase']='exercise';return r.step(aid)['attempt']
        try:
            a=newborn(aid,'Nadia') if child else adult(aid,'Parent');a['projects']=[{'id':'ordinary','object':'familiar exploratory movement' if child else 'ordinary conversation','means':[op],'cue_terms':['first_occasion'],'contextual_only':True,'status':'active'}]
            r.ledger.initialize(blank_world(),[a,adult('other','Other')]);r.cue(kind='domestic_occasion',tags=['first_occasion'],lasting_ticks=2)
            self.assertEqual(r.step(aid)['attempt'],op);self.assertIn('origin',actor()['forms'])
            ctl['phase']='idle';r.step('other');r.step('other');self.assertNotIn('origin',recruited())
            ctl['phase']='meaning'
            if mode=='forged':
                before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                with self.assertRaisesRegex(InvalidDevelopment,'UNKNOWN_PRIOR_EPISODE'):r.step(aid)
                self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));return {'mode':mode,'atomic':True}
            self.assertEqual(r.step('other' if passive else aid)['attempt'],'WAIT');self.assertEqual('meaning' in actor()['forms'],mode!='abstain')
            if mode!='abstain':
                self.assertEqual(actor()['forms']['meaning']['enables'],[])
                self.assertTrue(historical_form_standing(actor(),actor()['forms']['meaning']))
                self.assertEqual(len(actor()['projects']),1)
                self.assertIn('origin',recruited())
            snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()))
            ctl['phase']='other_wait';self.assertEqual(r.step('other')['attempt'],'WAIT')
            chosen=exercise();self.assertEqual(chosen,'WAIT' if mode=='abstain' else op)
            later=None
            if mode in ('recursive','passive_recursive'):
                r.cue(actor_id='other',kind='ordinary_quiet_sign',tags=['rest'],lasting_ticks=3)
                ctl['phase']='revision';self.assertEqual(r.step('other' if passive else aid)['attempt'],'REST')
                ctl['phase']='other_wait';self.assertEqual(r.step('other')['attempt'],'WAIT')
                self.assertEqual(actor()['forms']['revision']['historical_formation']['reconstitutive_target_witnesses'][0]['kind'],'RETAINED_FORMATION_ORIGIN')
                self.assertIn('revision',recruited());self.assertNotIn('origin',recruited());self.assertNotIn('meaning',recruited())
                later=exercise();self.assertEqual(later,'WAIT')
                ctl['phase']='other_wait';r.step('other');r.step('other');self.assertEqual(exercise(),op)
            if mode!='abstain':
                ctl['phase']='other_wait';r.step('other')
                intact=actor();f=intact['forms']['meaning'];receipt=f['historical_formation'];self.assertTrue(historical_form_standing(intact,f))
                self.assertIn('origin',recruited())
                self.assertTrue(historical_form_standing(intact,intact['forms']['origin']))
                for fieldset in [('historically_reconstitutive_edge',),('evidence',),('historically_reconstitutive_edge','evidence')]:
                    detached=deepcopy(intact);edge=next(x for x in detached['links'] if x['source']=='meaning' and x['target']=='origin')
                    for field in fieldset:edge.pop(field)
                    w=r.ledger.world()[1];s=compose(materialize(detached,w),actor_access(detached,w))
                    self.assertNotIn('origin',{x['id'] for x in s.recruited},fieldset)
                    self.assertTrue(historical_form_standing(detached,detached['forms']['origin']))
                if passive:self.assertEqual(receipt['reconstitutive_current_witness']['kind'],'RECEIVED_OTHER_SIGN')
                for event in [receipt['event'],receipt['prior_episodes'][0]['event']]:
                    for field,key in [('lived_genesis_episodes','event_ref'),('evidence_paths','event'),('participation_history','event_ref')]:
                        if passive and event==receipt['event'] and field!='evidence_paths':continue
                        detached=deepcopy(intact);detached[field]=[x for x in detached[field] if x.get(key)!=event]
                        self.assertFalse(historical_form_standing(detached,detached['forms']['meaning']),(field,event))
                        w=r.ledger.world()[1];s=compose(materialize(detached,w),actor_access(detached,w))
                        self.assertNotIn('meaning',{x['id'] for x in s.recruited})
                        if 'revision' in detached['forms']:self.assertFalse(historical_form_standing(detached,detached['forms']['revision']))
            self.assertNotIn(first,str(r.ledger.world()[1]));self.assertNotIn(first,str(r.ledger.actor('other')[1]));self.assertNotIn(first,str(r.see('other')));self.assertTrue(r.verify()['valid'])
            return {'actor':aid,'mode':mode,'actual_later':chosen,'inhibited':later,'new_projects':0}
        finally:r.close()
    def test_same_recursive_constructor_two_lives(self):
        with tempfile.TemporaryDirectory() as d:
            results=[self.arm(Path(d)/f'{child}-{mode}.db',child,mode) for child in (False,True) for mode in ('formed','abstain','recursive','forged','passive','passive_recursive')]
        print('H33',json.dumps(results),flush=True)
if __name__=='__main__':unittest.main()
