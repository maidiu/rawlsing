"""H01-M2: continuing material reproduction, not independent scientific validation."""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, newborn, blank_world, Attempt, copy
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.world import resolve, IndependentWorldAuthority
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.historical_social_reproduction import _care
from um_sorok_organism.continuity_clock import next_discontinuity
from um_sorok_organism.organism import ACTIONS


class MaterialReproductionH01(unittest.TestCase):
    def runtime(self, db, policy):
        def model(task, packet):
            if task=='development':
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='actor_attempt':
                action=policy['reply'] if packet.get('requesting_actor') else policy.get('own','REST')
                self.assertIn(action,{o['action'] for o in packet['options']})
                return {'task':task,'action':action}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def household(self, world, deny):
        mother=adult('mother','Mother')
        mother['projects']=[{'id':'care','object':'care for child',
            'means':['CARE','FEED'],'priority':.2,'cue_terms':['home'],'status':'active'}]
        other=adult('other','Other');other['body']['sensor']=.01
        if deny:
            for action in ('CARE','FEED'):
                world['institutional_access_rules'].append({'id':'no:'+action,
                    'source_ref':'authored:denied-home-care','location':'home',
                    'operation':action,'effective_from':0,'effective_until':None,
                    'all_of':[{'kind':'CURRENT_SITE','equals':'hall'}]})
        return [mother,adult('father','Father','workshop'),other,newborn('nadia','Nadia')]

    def arm(self, db, deny=False, refusal=False):
        policy={'reply':'REFUSE' if refusal else 'CARE'}
        rt=self.runtime(db,policy)
        try:
            w=blank_world();rt.ledger.initialize(w,self.household(w,deny))
            def step(a,op,**kw):return rt.step(a,requested_action=op,**kw)
            def world():return rt.ledger.world()[1]
            def body(a):return rt.ledger.actor(a)[1]['body']
            self.assertEqual(step('father','WORK')['status'],'PERFORMED')
            self.assertEqual(world()['accounts']['father'],.25)
            self.assertEqual(step('father','MOVE',object_ref='home')['status'],'PERFORMED')
            self.assertEqual(step('mother','PLEDGE_CARE',target='nadia')['status'],'PERFORMED')
            self.assertEqual(step('father','REST')['status'],'PERFORMED')
            before=copy(body('mother'));child=copy(body('nadia'))
            response=step('nadia','SIGNAL',target='mother')
            actual=not (deny or refusal)
            self.assertEqual(response['coactor'],policy['reply'])
            self.assertEqual(response['status'],'PERFORMED' if actual else 'PARTIAL')
            self.assertEqual(len(world()['social_reproductive_labor']),int(actual))
            self.assertEqual(world()['scheduled_obligations'][0]['status'],
                'FULFILLED_BY_ACTUAL_CARE' if actual else 'PENDING')
            if actual:
                labor=world()['social_reproductive_labor'][0]
                self.assertEqual((labor['giver'],labor['recipient']),('mother','nadia'))
                self.assertEqual(labor['giver_bodily_effort'],ACTIONS['CARE']['cost'])
                self.assertAlmostEqual(before['rest']-body('mother')['rest'],ACTIONS['CARE']['cost']+.006)
                self.assertGreater(body('nadia')['comfort'],child['comfort'])
                refs=world()['public_history'][-1]['coactor_contribution_cue_refs']
                actors=rt.ledger.actors()
                self.assertTrue(set(refs)<=set(actor_access(actors['father'],world()).access_receipts))
                self.assertFalse(set(refs)&set(actor_access(actors['other'],world()).access_receipts))
            else:
                self.assertLessEqual(body('nadia')['comfort'],child['comfort'])
            policy['reply']='REFUSE' if refusal else 'FEED'
            food=world()['sites']['home']['food']
            feed=step('nadia','SIGNAL',target='mother')
            self.assertEqual(feed['status'],'PERFORMED' if actual else 'PARTIAL')
            self.assertEqual(world()['sites']['home']['food'],food-int(actual))
            self.assertEqual(len(world()['material_feeding_events']),int(actual))
            self.assertEqual(step('father','MAKE_OBJECT')['status'],'PERFORMED')
            obj=next(iter(world()['material_objects']))
            self.assertEqual(step('father','SPEAK',object_ref=obj)['status'],'PERFORMED')
            self.assertEqual(step('nadia','INSPECT',object_ref=obj)['status'],'PERFORMED')
            self.assertEqual(step('father','REST')['status'],'PERFORMED')
            self.assertEqual(step('father','SING')['status'],'PERFORMED')
            self.assertEqual(step('mother','REST')['status'],'PERFORMED')
            self.assertEqual(step('mother','REPAIR',object_ref=obj)['status'],'PERFORMED')
            self.assertEqual(world()['material_objects'][obj]['owner'],'father')
            self.assertEqual(step('father','MOVE',object_ref='workshop')['status'],'PERFORMED')
            self.assertEqual(step('nadia','WAIT')['status'],'PERFORMED')
            end=copy(world());actors=rt.ledger.actors()
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        cold=self.runtime(db,policy)
        try:
            self.assertEqual(cold.ledger.world()[1],end)
            self.assertEqual(cold.ledger.actors(),actors)
            self.assertEqual(cold.step('mother')['attempt'],'REST')
            self.assertTrue(cold.verify()['valid'])
            return actors,end
        finally:cold.close()

    def test_joined_household_denial_and_independent_nonparticipation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            good,world=self.arm(p/'good.db')
            denied,denied_world=self.arm(p/'denied.db',deny=True)
            refused,refused_world=self.arm(p/'refused.db',refusal=True)
            self.assertGreater(good['nadia']['body']['nutrition'],denied['nadia']['body']['nutrition'])
            self.assertGreater(good['nadia']['body']['nutrition'],refused['nadia']['body']['nutrition'])
            self.assertEqual(world['accounts'],denied_world['accounts'])
            self.assertEqual(world['accounts'],refused_world['accounts'])

    def test_controlled_site_right_and_title_are_not_site_label(self):
        with tempfile.TemporaryDirectory() as d:
            for grant in (False,True):
                w=blank_world();w['sites']['hall'].update(stock=5,access='public',
                    material_use_grants=['maker'] if grant else [])
                rt=self.runtime(Path(d)/str(grant),{'reply':'REFUSE'})
                try:
                    rt.ledger.initialize(w,[adult('maker','Maker','hall'),adult('other','Other','hall')])
                    res=rt.step('maker',requested_action='MAKE_OBJECT')
                    self.assertEqual(res['status'],'PERFORMED' if grant else 'BLOCKED')
                    actual=rt.ledger.world()[1]
                    self.assertEqual(actual['sites']['hall']['stock'],3 if grant else 5)
                    if grant:
                        obj=next(iter(actual['material_objects']))
                        self.assertEqual(actual['material_objects'][obj]['owner'],'hall_board')
                        self.assertEqual(rt.step('other',requested_action='REPAIR',object_ref=obj)['status'],'BLOCKED')
                        self.assertEqual(rt.step('maker',requested_action='REPAIR',object_ref=obj)['status'],'PERFORMED')
                        actual=rt.ledger.world()[1]
                        self.assertEqual(actual['sites']['hall']['stock'],2)
                        self.assertEqual(actual['material_objects'][obj]['owner'],'hall_board')
                    else:self.assertFalse(actual['material_objects'])
                    self.assertTrue(rt.verify()['valid'])
                finally:rt.close()

    def test_overdue_opportunities_do_not_starve_other_bearer(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'clock.db',{'reply':'REFUSE','own':'REST'})
            try:
                rt.ledger.initialize(blank_world(),[adult('a','A'),adult('b','B'),newborn('nadia','Nadia')])
                for aid in ('a','b'):
                    self.assertEqual(rt.step(aid,requested_action='PLEDGE_CARE',target='nadia')['status'],'PERFORMED')
                first=rt.advance_to_discontinuity(horizon=30)
                # Cue expirations are lawful discontinuities too.
                while first['historical_discontinuity']['kind']!='OBLIGATION_DUE':
                    first=rt.advance_to_discontinuity(horizon=30)
                self.assertEqual(first['actor'],'a')
                self.assertEqual(first['attempted_operation'],'REST')
                second=rt.advance_to_discontinuity(horizon=30)
                while second['historical_discontinuity']['kind']!='OBLIGATION_DUE':
                    second=rt.advance_to_discontinuity(horizon=30)
                self.assertEqual(second['actor'],'b')
                obligations=rt.ledger.world()[1]['scheduled_obligations']
                self.assertEqual([x['status'] for x in obligations],['PENDING','PENDING'])
                self.assertEqual([len(x['opportunity_history']) for x in obligations],[1,1])
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_aggregate_care_cannot_mint_reserve_or_unsupported_benefit(self):
        w=blank_world();actors={'a':adult('a','A'),'nadia':newborn('nadia','Nadia')}
        actors['a']['body']['rest']=.001
        row=_care(w,actors,{'actor':'a','recipient':'nadia','location':'home',
            'hours_per_active_day':2,'provisional_exposure_fraction':1.,'source_ref':'authored:care'},0,100)
        self.assertEqual(actors['a']['body']['rest'],0)
        self.assertEqual(row['giver_rest_expenditure_model'],.001)
        self.assertGreater(row['uncovered_modeled_labor_hours'],0)
        self.assertLess(row['recipient_comfort_effect_model'],row['modeled_proposed_relief_before_bodily_saturation'])
        before=actors['nadia']['body']['comfort']
        row=_care(w,actors,{'actor':'a','recipient':'nadia','location':'home',
            'hours_per_active_day':2,'provisional_exposure_fraction':1.,'source_ref':'authored:care'},100,100)
        self.assertEqual(row['giver_rest_expenditure_model'],0)
        self.assertEqual(actors['nadia']['body']['comfort'],before)

    def test_selected_recipient_is_not_caller_or_third_party_substitution(self):
        w=blank_world();actors={a:adult(a,a) for a in ('a','b','c')}
        w['positions']={a:'home' for a in actors}
        actors['a']['projects']=[{'id':'p','means':['CARE'],'addressed_party_ref':'b','status':'active'}]
        intent='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
        p={'world_request':{'addressed_party_ref':'b'},'selected_project_refs':['p']}
        res=resolve(w,actors,Attempt('a','CARE',target='c',intention=intent,practical_selection=p))
        self.assertEqual(res.status,'BLOCKED')
        self.assertFalse(w['social_reproductive_labor'])
        res=resolve(w,actors,Attempt('a','CARE',target='b',intention=intent,practical_selection=p))
        self.assertEqual(res.status,'PERFORMED')
        self.assertEqual(w['social_reproductive_labor'][0]['recipient'],'b')


if __name__=='__main__':unittest.main()
