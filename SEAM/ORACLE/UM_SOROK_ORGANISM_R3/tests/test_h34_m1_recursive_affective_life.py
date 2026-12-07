"""Recursive affective constitution in ordinary care and expressive life.

Same owner, existing actions, no newly authored trajectory machinery. Controlled
semantic construction hypotheses, not evidence of spontaneous affect or feeling.
"""
import json, tempfile, unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.types import adult, newborn, blank_world, canonical
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.model_provider import SEMANTIC_TASK_INSTRUCTIONS
from um_sorok_organism.expectation_afterlife import _affect_history, exercised_affect_source_rows
from um_sorok_organism.constitution import compose, materialize, actor_access
from um_sorok_organism.historical_formation import historical_form_standing


class RecursiveAffectiveLife(unittest.TestCase):
    def test_constructive_prompt_surface_imports(self):
        instructions=SEMANTIC_TASK_INSTRUCTIONS['development']
        self.assertIn('earlier higher-order affect',instructions)
        self.assertIn("Other's actual sign",instructions)
        self.assertIn('private_comparison_options',SEMANTIC_TASK_INSTRUCTIONS['actor_attempt'])

    def arm(self, db, domain, mode):
        ctl={'phase':'origin','target':None,'depth':1,'offers':[],'selected':[]}
        op='CARE' if domain=='care' else 'SPEAK'
        meanings=(['Being close matters independently of getting things done.',
                   'My eagerness for closeness also leaves me exposed.',
                   'I can be uneasy about that very uneasiness.',
                   'I need not organize the relationship around escaping that feeling.'] if domain=='care' else
                  ['An ordinary exchange can be enjoyable without achieving anything.',
                   'I am uneasy at wanting that unearned welcome.',
                   'I can take pleasure in noticing the uneasiness rather than hiding it.',
                   'Even that pleasure need not become a demand to be heard.'])
        def policy(task,p):
            phase=ctl['phase'];aid=p.get('actor',{}).get('id')
            if task=='expression':
                for m in meanings:self.assertNotIn(m,canonical(p))
                return {'task':task,'surface':'An ordinary moment.'}
            if task=='actor_attempt':
                if aid!='person':return {'task':task,'action':'WAIT'}
                if phase=='origin':return {'task':task,'action':'REST','project_id':'ordinary'}
                if phase=='exercise':
                    q,=[q for q in p['practical_options'] if q.get('project_id')=='ordinary' and q['operation']==op]
                    ctl['selected']=deepcopy(q.get('course_affective_organizations',[]))
                    # No fixed model law: same situational policy reads actual
                    # acquired relation. A private interpretation is not a world fact.
                    if any(a['depth']==4 and a['course_orientation']=='APPROACH' for a in ctl['selected']):
                        return {'task':task,'practical_option_id':q['option_id']}
                if phase=='receive':return {'task':task,'action':'REST'}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            if aid!='person':return {'task':task,'candidates':[]}
            if phase=='appraise':
                q=p['historically_possible_delayed_appraisals'][0]
                return {'task':task,'candidates':[{'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':q['expectation_ref'],
                        'perceived_cue_ref':q['source_perceived_cue_ref'],'appraisal':'ACTOR_INTERPRETS_SUPPORTED'}]}
            if phase=='affect':
                ex=p['experience'];rows=p.get('historically_possible_activity_affects',[])
                qs=[q for q in rows if q['project_ref']=='ordinary' and q['object_affect_ref']==ctl['target']]
                self.assertTrue(qs,(ctl['depth'],rows));q=deepcopy(qs[0]);ctl['offers'].append(q)
                if ctl['depth']>=3:
                    self.assertEqual(ex['status'],'OBSERVED');self.assertIsNone(ex['own_action'])
                    self.assertIn('object_affect_constitution_digest',q)
                if ctl['depth']==4 and mode=='abstain':return {'task':task,'candidates':[]}
                if ctl['depth']==4 and mode=='forge':q['object_affect_constitution_digest']='forged'
                return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,'affect_name':'particular significance '+str(ctl['depth']),
                  'personal_sense':meanings[ctl['depth']-1], 'course_orientation':('WITHHOLD' if mode=='withhold' and ctl['depth']==4 else 'APPROACH' if ctl['depth']==4 else 'NO_DIRECT_TENDENCY')}]}
            if phase=='receive':
                sources=p.get('historically_exercised_affect_sources',[])
                ctl['receive']=deepcopy(sources)
                if mode!='approach':return {'task':task,'candidates':[]}
                q,=[q for q in sources if q['affect_ref']==ctl['target']]
                ex=p['experience'];sign,=[s for s in ex['perceived_cues'] if s.get('kind')=='performed_rest' and s.get('source_actor')=='person']
                return {'task':task,'candidates':[{'kind':'ADD_FORM','formation_basis':{'experience_ref':ex['ref'],'cue_refs':[sign['id']],
                      'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_affect_source_ref':q['id']},
                      'form':{'id':'new-significance','kind':'MEDIATOR','content':'A quiet interval need not be a verdict on the relationship.',
                              'cues':['rest'],'enables':['REST'],'scope':{'locations':['home']},'access':'tacit'}}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(str(db),semantic=svc)
        def actor():return rt.ledger.actor('person')[1]
        def rows():return actor()['expectations'][0]['affective_organizations']
        def reopen():
            nonlocal rt
            snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc)
            self.assertEqual(snap,(rt.ledger.world(),rt.ledger.actors()))
        try:
            a=adult('person','Mara');a['body'].update(rest=.85,nutrition=.95)
            p={'id':'ordinary','object':'continuing ordinary relation','means':['REST',op],'status':'active','priority':.5,
               'expected_difference':{'feature':'availability','direction':'PRESERVE','sign_tags':['wait']}}
            if domain=='care':p['addressed_party_ref']='child'
            a['projects']=[p]
            rt.ledger.initialize(blank_world(),[a,adult('other','Other'),newborn('child','Child')])
            self.assertEqual(rt.step('person')['status'],'PERFORMED')
            ctl['phase']='appraise';rt.step('person')
            ctl['phase']='affect';rt.step('person');self.assertEqual(rows()[0]['depth'],1)
            for depth in (2,3,4):
                ctl.update(phase='idle',depth=depth,target=rows()[-1]['id']);rt.step('person')
                ctl['phase']='affect';before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                if depth==4 and mode=='forge':
                    with self.assertRaisesRegex(InvalidDevelopment,'ACTIVITY_AFFECT_UNQUALIFIED_HISTORY'):rt.step('other')
                    self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                    self.assertTrue(rt.verify()['valid']);return {'domain':domain,'mode':mode,'atomic':True}
                rt.step('other' if depth>=3 else 'person')
                self.assertEqual([x['depth'] for x in rows()],list(range(1,depth+(0 if depth==4 and mode=='abstain' else 1))))
            intact=actor();exp=intact['expectations'][0];last=rows()[-1];ctl['target']=last['id']
            self.assertTrue(_affect_history(intact,exp,last));self.assertEqual(len(intact['projects']),1)
            # Every dependent relation has a separately required historical
            # chain; invalidating it cannot erase unrelated earlier life.
            if mode!='abstain':
                for ancestor in rows()[:-1]:
                    bad=deepcopy(intact);bad['expectations'][0]['affective_organizations']=[x for x in rows() if x['id']!=ancestor['id']]
                    self.assertFalse(_affect_history(bad,bad['expectations'][0],last))
                for i in range(len(rows())-1):
                    bad=deepcopy(intact);bad['expectations'][0]['affective_organizations'][i]['personal_sense']='changed ancestry'
                    self.assertFalse(_affect_history(bad,bad['expectations'][0],last))
                w=rt.ledger.world()[1];bad=deepcopy(intact);bad['evidence_paths']=[x for x in bad['evidence_paths'] if x['event']!=rows()[2]['origin_event_ref']]
                self.assertFalse(_affect_history(bad,bad['expectations'][0],last))
                opts=compose(materialize(bad,w),actor_access(bad,w)).candidate_actions
                ids={a['id'] for opt in opts for alt in opt.get('practical_alternatives',[]) for a in alt.get('course_affective_organizations',[])}
                self.assertNotIn(last['id'],ids)
            reopen();ctl['phase']='idle';rt.step('other')
            ctl['phase']='exercise';res=rt.step('person');self.assertEqual(res['attempt'],op if mode=='approach' else 'WAIT')
            self.assertEqual(res['status'],'PERFORMED')
            self.assertEqual({x['depth'] for x in ctl['selected']},set(range(1,4 if mode=='abstain' else 5)))
            ctl['phase']='receive';rt.step('person');state=actor()
            self.assertEqual('new-significance' in state['forms'],mode=='approach')
            if mode=='approach':
                form=state['forms']['new-significance'];self.assertTrue(historical_form_standing(state,form))
                self.assertEqual(form['historical_formation']['exercised_affect_use']['affect_ref'],last['id'])
                bad=deepcopy(state);bad['expectations'][0]['affective_organizations']=[x for x in bad['expectations'][0]['affective_organizations'] if x['id']!=exp['affective_organizations'][2]['id']]
                self.assertFalse(historical_form_standing(bad,form))
            self.assertEqual(len(state['projects']),1);self.assertTrue(rt.verify()['valid'])
            for m in meanings:
                self.assertNotIn(m,canonical(rt.ledger.world()));self.assertNotIn(m,canonical(rt.ledger.actor('other')[1]))
            return {'domain':domain,'mode':mode,'depth':last['depth'],'actual':res['attempt'],'further_formation':'new-significance' in state['forms']}
        finally:rt.close()

    def test_recursive_affect_across_ordinary_life(self):
        with tempfile.TemporaryDirectory() as d:
            result=[]
            for domain in ('expression','care'):
                for mode in ('approach','withhold','abstain','forge'):
                    with self.subTest(domain=domain,mode=mode):result.append(self.arm(Path(d)/(domain+mode+'.db'),domain,mode))
            print('H34',json.dumps(result,sort_keys=True),flush=True)
