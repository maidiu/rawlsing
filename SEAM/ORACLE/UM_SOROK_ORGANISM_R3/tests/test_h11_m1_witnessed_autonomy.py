"""Historically differentiated care and independently settled self-provision."""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy

from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.constitution import materialize, actor_access, compose
import test_h11_m2_reproductive_dependency as m2


class WitnessedAutonomy(unittest.TestCase):
    def arm(self, db, *, nominate=True, injected=False, absent=False,
            forge=False, policy=True, stock=10):
        state={'stage':'prior','offers':[],'selected':[]}
        def model(task,p):
            aid=p.get('actor',{}).get('id')
            if task=='actor_attempt':
                if aid=='mother' and state['stage']=='prior':
                    rows=[o for o in p.get('practical_options',[]) if
                        o.get('operation')=='CARE' and o.get('project_id')=='care']
                    self.assertTrue(rows)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='nadia':
                    rows=[o for o in p.get('practical_options',[]) if
                        o.get('operation')=='EAT' and o.get('project_id')=='own-meals'
                        and o.get('selected_self_meal_source')=='GIVER_HELD_FOOD']
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                if aid=='mother' and state['stage']=='later':
                    rows=[o for o in p.get('practical_options',[]) if
                        o.get('operation')=='CARE' and o.get('project_id')=='different_care']
                    state['selected'].append(deepcopy(rows))
                    if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if aid=='nadia':
                    for o in p.get('historically_possible_recurrent_routines',[]):
                        if o['basis']['operation']=='EAT':
                            return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE',
                                'basis':o['basis'],'window_days':90,'hours_per_active_day':1.,
                                'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                if aid=='mother' and state['stage']=='first_meal':
                    offers=p.get('historically_possible_autonomy_formations',[])
                    state['offers'].extend(deepcopy(offers))
                    if offers:
                        self.assertEqual(len(offers),1)
                        o=offers[0]
                        self.assertNotIn('GIVER_HELD_FOOD',str(o))
                        self.assertNotIn('pool_before',str(o))
                        self.assertNotIn('selected_self_meal_receipt',str(p['experience']))
                        if nominate or forge:
                            return {'task':task,'candidates':[{'kind':'ADD_FORM',
                                'witnessed_autonomy_basis_ref':'forged' if forge else o['id'],
                                'formation_basis':{'experience_ref':p['experience']['ref'],
                                    'cue_refs':[o['witnessed_eat_cue_ref'],o['recipient_presence_ref']],
                                    'prior_episode_refs':[r['episode_ref'] for r in o['prior_exercised_care']],
                                    'source_form_refs':[]},
                                'form':{'id':'different_care_form','kind':'RELATIONAL_INVESTMENT',
                                    'content':'Making room for what Nadia can do while remaining available to her.',
                                    'cues':['nadia'],'enables':['CARE'],'strength':.8,
                                    'scope':{'locations':['home'],'counterpart':'nadia'}},
                                'new_undertaking':{'id':'different_care','object':'shared ordinary time',
                                    'motive':'Attend to her beyond the immediate provision of food.',
                                    'means':['CARE'],'addressed_party_ref':'nadia','priority':.8}}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'An ordinary day.'}
            raise AssertionError(task)
        def open_rt():
            return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
        rt=open_rt()
        try:
            w=blank_world();w['holdings']={'nadia':{'food':stock+3},'mother':{'food':20}}
            a=adult('mother','Mother');a['body']['rest']=.9
            a['projects']=[{'id':'care','object':'care for child','means':['CARE','FEED'],
                'addressed_party_ref':'nadia','status':'active'}]
            n=newborn('nadia','Nadia');n['age_days']=365
            n['projects']=[{'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'}]
            rt.ledger.initialize(w,[a,n,adult('other','Other')])
            result=(rt.step('mother',requested_action='CARE',target='nadia') if injected else rt.step('mother'))
            self.assertEqual((result['attempt'],result['status']),('CARE','PERFORMED'))
            if absent:
                self.assertEqual(rt.step('mother',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            state['stage']='first_meal'
            before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            if forge:
                with self.assertRaisesRegex(InvalidDevelopment,'AUTONOMY_FORMATION_UNQUALIFIED_WITNESS'):
                    rt.step('nadia')
                self.assertEqual(before,(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']))
                return
            self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            self.assertEqual(bool(state['offers']),not (injected or absent))
            formed=nominate and not (injected or absent)
            self.assertEqual('different_care_form' in rt.ledger.actor('mother')[1]['forms'],formed)
            if absent:
                self.assertEqual(rt.step('mother',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            state['stage']='train'
            for _ in range(2):
                self.assertEqual(rt.step('nadia')['status'],'PERFORMED')
            # Actual self-meal contribution, not a maternal inference of the
            # aggregate, changes material cost under the existing H11 policy.
            rows=m2.ReproductiveDependency().processes(rt,policy=policy)
            rt.background(10,rows)
            w=rt.ledger.world()[1]
            self.assertEqual(sum(x['consumed_food_units'] for x in w.get('material_self_meal_periods',[])),stock)
            self.assertEqual(w['material_provisioning_periods'][-1]['consumed_food_units'],10-stock if policy else 10)
            a=rt.ledger.actor('mother')[1]
            if formed:
                def recruits(actor, world):
                    return {f['id'] for f in compose(materialize(actor,world),actor_access(actor,world)).recruited}
                self.assertIn('different_care_form',recruits(a,w))
                basis=a['forms']['different_care_form']['historical_formation']['witnessed_autonomy_basis']['offer']
                sever=deepcopy(a)
                sever['evidence_paths']=[x for x in sever['evidence_paths'] if x['event']!=basis['event_ref']]
                self.assertNotIn('different_care_form',recruits(sever,w))
                displaced=deepcopy(w);displaced['positions']['nadia']='workshop'
                self.assertNotIn('different_care_form',recruits(a,displaced))
            stored=(rt.ledger.world()[1],rt.ledger.actors())
        finally:rt.close()
        rt=open_rt()
        try:
            self.assertEqual((rt.ledger.world()[1],rt.ledger.actors()),stored)
            state['stage']='later'
            result=rt.step('mother')
            self.assertEqual(result['attempt'],'CARE' if formed else 'WAIT')
            self.assertEqual(bool(state['selected'][-1]),formed)
            if formed:
                self.assertEqual(result['status'],'PERFORMED')
            self.assertTrue(rt.verify()['valid'])
            return stored
        finally:rt.close()

    def test_same_material_world_different_formed_care(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);yes=self.arm(p/'yes');no=self.arm(p/'no',nominate=False)
            self.assertEqual(yes[0]['holdings'],no[0]['holdings'])
            self.assertEqual(yes[1]['mother']['body'],no[1]['mother']['body'])

    def test_visible_act_not_aggregate_relief(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);relieved=self.arm(p/'relieved');ordinary=self.arm(p/'ordinary',policy=False)
            self.assertGreater(relieved[1]['mother']['body']['rest'],ordinary[1]['mother']['body']['rest'])
            self.assertIn('different_care_form',ordinary[1]['mother']['forms'])

    def test_actual_prior_care_and_personal_reception_required(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);self.arm(p/'injected',injected=True);self.arm(p/'absent',absent=True)

    def test_forged_basis_atomically_rejected(self):
        with tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'forged',forge=True)

if __name__=='__main__':unittest.main()
