"""An actual acquired contradiction can condition a particular future course."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
from live_turn_port_r38 import LiveTurnSession


def policy(matches,project='rest'):
    return {'actions':[{'action':'REST','option_match':{'project_id':project},
                        'course_affect_matches':matches},{'action':'WAIT'}],
            'formation':{'base':'NONE','rules':[]}}


class CourseAffectDependencies(unittest.TestCase):
    def arm(self,db,opposition,through=5):
        phase={'n':0}
        def model(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if phase['n']==0:
                    rows=[q for q in p['practical_options'] if q.get('project_id')=='rest' and q['operation']=='REST']
                    self.assertEqual(len(rows),1)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'REST'}
            if task=='development':
                n=phase['n'];out=[]
                if n in (1,3):
                    q=p['historically_possible_delayed_appraisals'][0]
                    out=[{'kind':'APPRAISE_EXPECTED_DIFFERENCE','expectation_ref':q['expectation_ref'],
                          'perceived_cue_ref':q['source_perceived_cue_ref'],'appraisal':'MEANING_UNRESOLVED'}]
                if n in (2,4):
                    q=next(a for a in p['historically_possible_activity_affects'] if a['object_affect_ref'] is None)
                    if n==2 or opposition:out=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':q,
                        'affect_name':'quiet attraction' if n==2 else 'unease',
                        'personal_sense':'Rest has acquired a particular significance.',
                        'course_orientation':'APPROACH' if n==2 else 'WITHHOLD'}]
                return {'task':task,'candidates':out}
            raise AssertionError(task)
        service=ValidatingSemanticService(CallbackLLMProvider(model))
        rt=ConstitutiveRuntime(str(db),semantic=service)
        try:
            a=adult('a','A');a['projects']=[{'id':'rest','object':'particular resting practice','means':['REST'],
                'priority':.7,'status':'active','expected_difference':{'feature':'a certain sign','direction':'MORE','sign_tags':['rest']}},
                {'id':'other-rest','object':'another practical end','means':['REST'],'priority':.3,'status':'active'}]
            rt.ledger.initialize(blank_world(),[a])
            for n in range(through):
                phase['n']=n;self.assertEqual(rt.step('a')['status'],'PERFORMED')
            # Keep a native present sign without inventing any affective history.
            rt.cue(kind='ordinary_contact',tags=['rest'],description='A sign.',lasting_ticks=4)
            affects=[a for e in rt.ledger.actor('a')[1]['expectations'] for a in e.get('affective_organizations',[])]
            self.assertEqual(len(affects),2 if opposition and through==5 else 1)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        return affects

    def test_actual_opposed_course_cold_continuation(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);formed=self.arm(root/'formed.db',True);absent=self.arm(root/'absent.db',False)
            matches=[{'ref':a['id'],'orientation':a['course_orientation']} for a in formed]
            # Same deterministic history up to the optional second acquisition.
            self.assertEqual(absent[0]['id'],formed[0]['id'])
            for name,expected in [('formed','REST'),('absent','WAIT')]:
                rt=ConstitutiveRuntime(str(root/(name+'.db')));requests=[]
                owner=self
                class Provider:
                    def call(self,request):
                        requests.append(request);p=request['principal_packet']
                        rule=policy(matches);policy_check(rule)
                        if name=='formed':
                            rows=[q for q in p['practical_options'] if q.get('project_id')=='rest' and q['operation']=='REST']
                            owner.assertEqual(len(rows),1);row=rows[0]
                            owner.assertEqual(row['affective_course_status'],'OPPOSED_AFFECTIVE_ORIENTATIONS')
                            owner.assertEqual({a['id'] for a in row['course_affective_organizations']},{m['ref'] for m in matches})
                            bad_cases=[]
                            bad=deepcopy(p);bad['situated']['currents']=[c for c in bad['situated']['currents'] if c.get('ref')!=matches[1]['ref']];bad_cases.append(bad)
                            bad=deepcopy(p);bad['situated']['currents']+= [c for c in bad['situated']['currents'] if c.get('ref')==matches[0]['ref']];bad_cases.append(bad)
                            bad=deepcopy(p);bad['accessible']['world_clock']+=1;bad_cases.append(bad)
                            bad=deepcopy(p);bad['requesting_actor']='another';bad_cases.append(bad)
                            bad=deepcopy(p);bad['practical_options'].append(deepcopy(row));bad_cases.append(bad)
                            for bad in bad_cases:
                                owner.assertEqual(ConditionalPolicy({'a':rule}).propose('actor_attempt',bad)['action'],'WAIT')
                            owner.assertEqual(ConditionalPolicy({'a':policy(matches,'other-rest')}).propose('actor_attempt',p)['action'],'WAIT')
                        return {'policies':{'a':rule}}
                session=LiveTurnSession(rt,Provider(),root/(name+'-owner.sqlite'),sourcefree_attested=True)
                try:
                    actual=session.continue_independent();self.assertEqual(actual['beats_committed'],1)
                    self.assertEqual(rt.ledger.latest_event()['envelope']['payload']['attempt']['action'],expected)
                    self.assertEqual(len(requests),1);self.assertTrue(rt.verify()['valid'])
                    receipt=session.custody.receipts()[-1]
                    self.assertEqual(receipt['conditional_routes']['checkpoint_course_affects_'+('matched' if name=='formed' else 'unmet')],1)
                finally:session.close();rt.close()

    def test_policy_refusals(self):
        good={'ref':'a','orientation':'APPROACH'}
        for matches in ([],[good,good],[{'ref':'a','orientation':'JOY'}],[{'ref':'a','orientation':'APPROACH','actor':'b'}],[good]*5):
            with self.assertRaisesRegex(RecursionRefusal,'GEN_COURSE_AFFECT_MATCH'):policy_check(policy(matches))
        p=policy([good]);p['actions'][0].pop('option_match')
        with self.assertRaisesRegex(RecursionRefusal,'GEN_COURSE_AFFECT_MATCH'):policy_check(p)
